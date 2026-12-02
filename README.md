# AWS Core Banking Event Platform

A cloud-hosted demonstration of Apache Fineract integrated with
PostgreSQL, Apache Kafka and a downstream event consumer.

## Technology

- Apache Fineract 1.16.1
- Java 25
- PostgreSQL 18+
- Apache Kafka
- Python event consumer with Avro decoding
- Amazon EC2, RDS, ECR and CloudWatch
- Terraform infrastructure as code
- GitHub Actions CI/CD

## Event workflow

1. Create a synthetic client through the Fineract API.
2. Fineract persists the client and its business event.
3. Fineract's external event processor publishes the event to Kafka.
4. The consumer decodes the Avro message.
5. The consumer validates and processes the event.
6. Processing results are logged and duplicates are handled safely.

## Safety

This is a demonstration environment.
Use synthetic data only. No real customer records or funds.

A cloud deployment project integrating Apache Fineract with
PostgreSQL, Apache Kafka and a downstream event consumer.
