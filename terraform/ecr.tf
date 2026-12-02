resource "aws_ecr_repository" "fineract" {
  name                 = "banking-fineract"
  image_tag_mutability = "IMMUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  encryption_configuration {
    encryption_type = "AES256"
  }

  tags = {
    Name      = "banking-fineract"
    Component = "core-banking"
  }
}

resource "aws_ecr_repository" "consumer" {
  name                 = "banking-event-consumer"
  image_tag_mutability = "IMMUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  encryption_configuration {
    encryption_type = "AES256"
  }

  tags = {
    Name      = "banking-event-consumer"
    Component = "event-consumer"
  }
}

resource "aws_ecr_lifecycle_policy" "fineract" {
  repository = aws_ecr_repository.fineract.name

  policy = jsonencode({
    rules = [{
      rulePriority = 1
      description  = "Retain the latest five images"
      selection = {
        tagStatus   = "any"
        countType   = "imageCountMoreThan"
        countNumber = 5
      }
      action = {
        type = "expire"
      }
    }]
  })
}

resource "aws_ecr_lifecycle_policy" "consumer" {
  repository = aws_ecr_repository.consumer.name

  policy = jsonencode({
    rules = [{
      rulePriority = 1
      description  = "Retain the latest five images"
      selection = {
        tagStatus   = "any"
        countType   = "imageCountMoreThan"
        countNumber = 5
      }
      action = {
        type = "expire"
      }
    }]
  })
}
