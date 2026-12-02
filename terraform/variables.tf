variable "aws_region" {
  description = "AWS deployment region"
  type        = string
  default     = "us-east-1"
}

variable "aws_profile" {
  description = "AWS CLI profile used by Terraform"
  type        = string
  default     = "terraform"
}

variable "aws_account_id" {
  description = "Expected AWS account ID"
  type        = string
  default     = "532199362607"
}

variable "project_name" {
  description = "Project resource naming prefix"
  type        = string
  default     = "banking-platform"
}

variable "vpc_id" {
  description = "Existing default VPC"
  type        = string
  default     = "vpc-0c509baaf8a234d31"
}
