# Architecture and Deployment Decisions

## Fineract

Pinned release: 1.16.1

Runtime baseline:
- Java 25
- PostgreSQL 18+
- Production resource requirements remain subject to deployment validation.

Build the application image in GitHub Actions, not on the
small administration EC2 instance.

## Event integration

Enable both:
- FINERACT_EXTERNAL_EVENTS_ENABLED=true
- FINERACT_EXTERNAL_EVENTS_KAFKA_ENABLED=true

Kafka bootstrap server:
- kafka:9092 (inside the application Docker network)

Topic:
- external-events

Fineract external business events are Avro serialized.
The consumer must decode the official Fineract Avro message
and event schemas. It must not assume that Kafka values are JSON.

## AWS

Region: us-east-1

Existing infrastructure:
- VPC: vpc-0c509baaf8a234d31
- Application security group: sg-0ae2b4c076301293b
- Database security group: sg-08b5062aded218dba
- RDS subnet group: banking-platform-db-subnets
- ECR repositories:
  - banking-fineract
  - banking-event-consumer

No NAT Gateway, RDS instance, application EC2 or ElastiCache
has been provisioned yet.

## Cost and security controls

- Validate cost before creating hourly resources.
- Keep RDS private.
- Do not expose Kafka publicly.
- Access Fineract through a restricted SSH tunnel.
- Use synthetic data only.
- Prefer GitHub OIDC over long-lived AWS access keys.
