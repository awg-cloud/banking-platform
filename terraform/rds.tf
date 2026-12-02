resource "aws_db_instance" "banking" {
  identifier = "${var.project_name}-postgres"

  engine         = "postgres"
  engine_version = "18.3"
  instance_class = "db.t4g.medium"

  allocated_storage = 20
  storage_type      = "gp3"
  storage_encrypted = true

  db_name  = null
  username = "fineract_admin"

  manage_master_user_password = true

  db_subnet_group_name   = aws_db_subnet_group.banking.name
  vpc_security_group_ids = [aws_security_group.database.id]

  availability_zone   = "us-east-1a"
  multi_az            = false
  publicly_accessible = false

  backup_retention_period = 1

  auto_minor_version_upgrade = false
  apply_immediately          = true

  deletion_protection = false
  skip_final_snapshot = true

  copy_tags_to_snapshot = true

  tags = {
    Name = "${var.project_name}-postgres"
    Tier = "database"
  }
}
