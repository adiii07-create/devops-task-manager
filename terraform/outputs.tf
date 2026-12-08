output "ecr_repository_url" {
  value       = aws_ecr_repository.app.repository_url
  description = "ECR image repository URL"
}

output "ec2_instance_id" {
  value       = aws_instance.app.id
  description = "EC2 instance ID for SSM deployment"
}

output "ec2_public_ip" {
  value       = aws_instance.app.public_ip
  description = "Public IP for the demo API"
}

output "api_url" {
  value       = "http://${aws_instance.app.public_ip}:8000"
  description = "Demo API base URL; configure HTTPS before production"
}

output "github_actions_role_arn" {
  value       = aws_iam_role.github_actions.arn
  description = "Set this as GitHub Actions secret AWS_ROLE_TO_ASSUME"
}
