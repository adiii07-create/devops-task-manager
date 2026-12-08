output "ecr_repository_url" {
  value = aws_ecr_repository.app.repository_url
  description = "ECR image repository URL"
}

output "ec2_instance_id" {
  value = data.aws_instance.app.id
  description = "Existing EC2 instance ID used for deployment"
}

output "ec2_instance_type" {
  value = data.aws_instance.app.instance_type
  description = "Type of the existing deployment target"
}

output "github_actions_role_arn" {
  value = aws_iam_role.github_actions.arn
  description = "GitHub Actions role ARN"
}

output "ec2_instance_profile_arn" {
  value = aws_iam_instance_profile.ec2.arn
  description = "Profile to consider only if the instance has no suitable existing profile"
}
