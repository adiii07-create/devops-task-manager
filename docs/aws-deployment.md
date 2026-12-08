# AWS deployment guide (Sydney — ap-southeast-2)

## Prerequisites

- An AWS account with permission to create EC2, ECR, IAM, security groups and an OIDC provider.
- Terraform >= 1.6, AWS CLI v2 and Git.
- Repository: `adiii07-create/devops-task-manager`.

Never paste AWS keys, private keys or account credentials into GitHub files or chat.

## 1. Configure Terraform

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`. Set `app_allowed_cidr` to your public IP in CIDR format (for example `203.0.113.10/32`). Keep `ssh_allowed_cidr = []`; administration is designed for Systems Manager Session Manager.

Configure AWS CLI locally using `aws configure` or an AWS SSO profile, then:

```bash
aws sts get-caller-identity
terraform init
terraform fmt -recursive
terraform validate
terraform plan
terraform apply
```

Review the plan and cost before confirming. This creates an EC2 instance, ECR repository, instance role/profile, security group, GitHub OIDC provider and deployment role.

If an OIDC provider already exists in the account, import it instead of creating a duplicate:

```bash
terraform import aws_iam_openid_connect_provider.github arn:aws:iam::<ACCOUNT_ID>:oidc-provider/token.actions.githubusercontent.com
```

If the ECR repository already exists, import it:

```bash
terraform import aws_ecr_repository.app devops-task-manager
```

## 2. Configure GitHub Actions

In GitHub repository Settings -> Secrets and variables -> Actions, add:

Secret:
- `AWS_ROLE_TO_ASSUME`: Terraform output `github_actions_role_arn`

Variables:
- `AWS_REGION`: `ap-southeast-2`
- `ECR_REPOSITORY`: `devops-task-manager`
- `EC2_INSTANCE_ID`: Terraform output `ec2_instance_id`
- `ENABLE_AWS_DEPLOYMENT`: `true`
- `ENABLE_EC2_DEPLOY`: `true`

The role trust policy permits only the configured repository and branch. The workflow uses OIDC; do not create long-lived AWS access-key secrets.

## 3. Deploy and verify

Merge the tested feature branch into `main`. A push to main runs CI, pushes an image to ECR, then deploys it to EC2 through SSM.

Check the Actions run logs, then test the Terraform output `api_url`:

```bash
curl http://<EC2_PUBLIC_IP>:8000/health
curl http://<EC2_PUBLIC_IP>:8000/metrics
```

The EC2 instance needs outbound internet access to pull ECR images and communicate with SSM. Inspect the VPC/subnet routing in your AWS account before applying.

## 4. Clean up

When finished, destroy resources to avoid ongoing charges:

```bash
terraform destroy
```

Review the destroy plan first and export anything needed. EC2 and ECR resources may incur charges while provisioned.

## Cost and security

- EC2, EBS, ECR storage, public IPv4 and data transfer can incur charges.
- The sample API port is exposed only to the CIDR configured in Terraform. Restrict it to your IP for a learning demo.
- The API has no authentication and must not be used for sensitive data.
- Add HTTPS, a reverse proxy/load balancer and authentication before production.
- Keep Terraform state private. Never commit state, plans or real tfvars.
