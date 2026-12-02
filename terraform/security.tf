resource "aws_security_group" "app" {
  name        = "${var.project_name}-app-sg"
  description = "Application host access from the existing admin EC2"
  vpc_id      = data.aws_vpc.project.id

  ingress {
    description     = "SSH from administration EC2 security group"
    from_port       = 22
    to_port         = 22
    protocol        = "tcp"
    security_groups = ["sg-0de96578b170c396f"]
  }

  egress {
    description = "Outbound application traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-app-sg"
    Tier = "application"
  }
}

resource "aws_security_group" "database" {
  name        = "${var.project_name}-database-sg"
  description = "PostgreSQL access restricted to application security group"
  vpc_id      = data.aws_vpc.project.id

  tags = {
    Name = "${var.project_name}-database-sg"
    Tier = "database"
  }
}

resource "aws_vpc_security_group_ingress_rule" "database_from_app" {
  security_group_id            = aws_security_group.database.id
  referenced_security_group_id = aws_security_group.app.id

  description = "PostgreSQL access from application host"
  ip_protocol = "tcp"
  from_port   = 5432
  to_port     = 5432

  tags = {
    Name = "${var.project_name}-postgres-from-app"
  }
}
