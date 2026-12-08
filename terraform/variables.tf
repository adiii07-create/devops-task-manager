variable "aws_region" {
  description = "AWS region where the existing EC2 instance is running"
  type = string
  default = "ap-southeast-2"
}

variable "project_name" {
  description = "Resource name prefix"
  type = string
  default = "devops-task-manager"
}

variable "ec2_instance_id" {
  description = "Existing EC2 instance ID; Terraform will not create or replace it"
  type = string
}

variable "github_repository" {
  description = "GitHub repository allowed to assume the deployment role"
  type = string
  default = "adiii07-create/devops-task-manager"
}

variable "github_branch" {
  description = "Branch allowed to deploy"
  type = string
  default = "main"
}
