output "vpc_id" {
  description = "Existing VPC used by the project"
  value       = data.aws_vpc.project.id
}

output "private_subnet_ids" {
  description = "Private subnet IDs for database services"
  value = {
    for key, subnet in aws_subnet.private : key => subnet.id
  }
}

output "private_subnet_cidrs" {
  description = "Private subnet CIDR blocks"
  value = {
    for key, subnet in aws_subnet.private : key => subnet.cidr_block
  }
}

output "application_security_group_id" {
  value = aws_security_group.app.id
}

output "database_security_group_id" {
  value = aws_security_group.database.id
}

output "database_subnet_group_name" {
  value = aws_db_subnet_group.banking.name
}

output "fineract_ecr_repository_url" {
  value = aws_ecr_repository.fineract.repository_url
}

output "consumer_ecr_repository_url" {
  value = aws_ecr_repository.consumer.repository_url
}

output "database_endpoint" {
  description = "Private PostgreSQL endpoint"
  value       = aws_db_instance.banking.address
}

output "database_port" {
  value = aws_db_instance.banking.port
}

output "database_master_secret_arn" {
  description = "Secrets Manager ARN containing the RDS master credentials"
  value       = aws_db_instance.banking.master_user_secret[0].secret_arn
}
