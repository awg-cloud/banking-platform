import io
import json
import logging
import os
import signal
import sys
from pathlib import Path

from confluent_kafka import Consumer, KafkaError
from fastavro import parse_schema, schemaless_reader

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("banking-event-consumer")

SCHEMA_DIR = Path(__file__).parent / "schemas"

MESSAGE_SCHEMA_NAME = "org.apache.fineract.avro.MessageV1"
BULK_SCHEMA_NAME = "org.apache.fineract.avro.BulkMessagePayloadV1"


def replace_bigdecimal(schema):
    """Expand Fineract's custom bigdecimal marker into Avro decimal."""
    if isinstance(schema, str):
        if schema == "bigdecimal":
            return {
                "type": "bytes",
                "logicalType": "decimal",
                "precision": 27,
                "scale": 8,
            }
        return schema

    if isinstance(schema, list):
        return [replace_bigdecimal(item) for item in schema]

    if isinstance(schema, dict):
        return {
            key: replace_bigdecimal(value)
            for key, value in schema.items()
        }

    return schema


def load_schemas():
    """Load Fineract schemas and resolve named-type dependencies."""
    raw_schemas = []

    for path in SCHEMA_DIR.rglob("*.avsc"):
        with path.open(encoding="utf-8") as file:
            schema = json.load(file)

        schema = replace_bigdecimal(schema)
        raw_schemas.append((path, schema))

    named_schemas = {}
    parsed_schemas = {}
    pending = list(raw_schemas)

    # Resolve schemas iteratively so referenced Avro records are available.
    while pending:
        remaining = []
        progress = False

        for path, raw_schema in pending:
            namespace = raw_schema.get("namespace", "")
            name = raw_schema.get("name")

            if not name:
                logger.warning("Skipping schema without a name: %s", path)
                continue

            fullname = f"{namespace}.{name}" if namespace else name

            try:
                parsed = parse_schema(
                    raw_schema,
                    named_schemas=named_schemas,
                )
                parsed_schemas[fullname] = parsed
                progress = True

            except Exception:
                remaining.append((path, raw_schema))

        if not progress:
            unresolved = [str(path) for path, _ in remaining]
            raise RuntimeError(
                "Unable to resolve Avro schema dependencies: "
                + ", ".join(unresolved[:15])
            )

        pending = remaining

    required = [
        MESSAGE_SCHEMA_NAME,
        BULK_SCHEMA_NAME,
        "org.apache.fineract.avro.BulkMessageItemV1",
        "org.apache.fineract.avro.client.v1.ClientDataV1",
    ]

    missing = [name for name in required if name not in parsed_schemas]
    if missing:
        raise RuntimeError(f"Required Avro schemas missing: {missing}")

    logger.info("Loaded %d Avro schemas", len(parsed_schemas))
    return parsed_schemas


def decode_avro(data, schema):
    # Fineract uses Avro single-object encoding:
    # marker (C3 01) + 8-byte schema fingerprint + Avro datum.
    if data[:2] == b"\xC3\x01":
        data = data[10:]

    return schemaless_reader(io.BytesIO(data), schema)


def process_event(event_type, category, schema_name, payload, context):
    """
    Initial business-event handler.
    Deliberately logs metadata only; no customer PII.
    """
    payload_id = payload.get("id") if isinstance(payload, dict) else None

    if schema_name == "org.apache.fineract.avro.client.v1.ClientDataV1":
        logger.info(
            "Client event received | type=%s category=%s "
            "tenant=%s client_id=%s active=%s",
            event_type,
            category,
            context.get("tenantId"),
            payload_id,
            payload.get("active"),
        )
    else:
        logger.info(
            "Business event received | type=%s category=%s "
            "schema=%s tenant=%s record_id=%s",
            event_type,
            category,
            schema_name,
            context.get("tenantId"),
            payload_id,
        )


def process_single_event(
    event_type,
    category,
    schema_name,
    data,
    context,
    schemas,
):
    schema = schemas.get(schema_name)

    if schema is None:
        raise ValueError(f"Unknown event schema: {schema_name}")

    payload = decode_avro(data, schema)

    process_event(
        event_type,
        category,
        schema_name,
        payload,
        context,
    )


def process_message(raw_message, schemas):
    envelope = decode_avro(
        raw_message,
        schemas[MESSAGE_SCHEMA_NAME],
    )

    context = {
        "messageId": envelope["id"],
        "tenantId": envelope["tenantId"],
        "idempotencyKey": envelope["idempotencyKey"],
        "createdAt": envelope["createdAt"],
        "businessDate": envelope["businessDate"],
    }

    schema_name = envelope["dataschema"]

    if schema_name == BULK_SCHEMA_NAME:
        bulk = decode_avro(
            envelope["data"],
            schemas[BULK_SCHEMA_NAME],
        )

        logger.info(
            "Bulk message received | message_id=%s item_count=%d",
            context["messageId"],
            len(bulk["datas"]),
        )

        for item in bulk["datas"]:
            process_single_event(
                item["type"],
                item["category"],
                item["dataschema"],
                item["data"],
                context,
                schemas,
            )
    else:
        process_single_event(
            envelope["type"],
            envelope["category"],
            schema_name,
            envelope["data"],
            context,
            schemas,
        )


def main():
    bootstrap = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
    topic = os.getenv("KAFKA_TOPIC", "external-events")
    group_id = os.getenv("KAFKA_GROUP_ID", "banking-event-consumer")

    schemas = load_schemas()

    consumer = Consumer({
        "bootstrap.servers": bootstrap,
        "group.id": group_id,
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
    })

    stopping = False

    def stop_handler(signum, frame):
        nonlocal stopping
        stopping = True
        logger.info("Shutdown signal received")

    signal.signal(signal.SIGTERM, stop_handler)
    signal.signal(signal.SIGINT, stop_handler)

    consumer.subscribe([topic])
    logger.info(
        "Kafka consumer started | brokers=%s topic=%s group=%s",
        bootstrap,
        topic,
        group_id,
    )

    try:
        while not stopping:
            message = consumer.poll(1.0)

            if message is None:
                continue

            if message.error():
                if message.error().code() == KafkaError._PARTITION_EOF:
                    continue

                raise RuntimeError(str(message.error()))

            try:
                process_message(message.value(), schemas)

                # Commit only after the entire message has been processed.
                consumer.commit(message=message, asynchronous=False)

            except Exception:
                logger.exception(
                    "Message processing failed; offset not committed "
                    "| topic=%s partition=%s offset=%s",
                    message.topic(),
                    message.partition(),
                    message.offset(),
                )
                raise

    finally:
        consumer.close()
        logger.info("Kafka consumer stopped")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        logger.exception("Consumer terminated")
        sys.exit(1)
