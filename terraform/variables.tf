variable "aws_region" {
  description = "AWS region for the project"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Resource name prefix"
  type        = string
  default     = "devops-task-manager"
}

variable "instance_type" {
  description = "EC2 instance type; t3.micro is suitable only for a light learning demo"
  type        = string
  default     = "t3.small"
}

variable "ssh_allowed_cidr" {
  description = "Your public IP in CIDR notation for optional SSH. Use an empty list to disable SSH."
  type        = list(string)
  default     = []
}

variable "app_allowed_cidr" {
  description = "CIDRs allowed to reach the demo API on port 8000"
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

variable "github_repository" {
  description = "GitHub owner/repository allowed to assume the deployment role"
  type        = string
  default     = "adiii07-create/devops-task-manager"
}

variable "github_branch" {
  description = "Branch allowed to deploy"
  type        = string
  default     = "main"
}

variable "public_key" {
  description = "Optional SSH public key material; leave empty when using SSM only"
  type        = string
  default     = ""
}
