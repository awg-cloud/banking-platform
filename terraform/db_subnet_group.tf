resource "aws_db_subnet_group" "banking" {
  name        = "${var.project_name}-db-subnets"
  description = "Private subnets for the banking PostgreSQL database"

  subnet_ids = [
    aws_subnet.private["private_a"].id,
    aws_subnet.private["private_b"].id
  ]

  tags = {
    Name = "${var.project_name}-db-subnets"
    Tier = "database"
  }
}
