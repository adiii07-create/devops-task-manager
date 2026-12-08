# AWS deployment guide (Sydney — ap-southeast-2)

This configuration reuses an existing EC2 instance. It does not create a VPC, subnet, security group, key pair, or EC2 instance.

## Target instance

The selected target is `i-059a9940de286cc42` (t3.micro). The stopped instance `i-077fc696b4c455adc` is not used. Confirm the target is running in Sydney (`ap-southeast-2`) before continuing.

## 1. Inspect before applying

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
aws sts get-caller-identity
aws ec2 describe-instances --region ap-southeast-2 --instance-ids i-059a9940de286cc42 --query 'Reservations[0].Instances[0].[State.Name,InstanceType,IamInstanceProfile.Arn,PublicIpAddress,VpcId,SubnetId]' --output table
```

Use an approved AWS CLI profile or AWS SSO. Never paste AWS keys, private keys or account credentials into GitHub files or chat.

Run validation and inspect the plan:

```bash
terraform init
terraform fmt -recursive
terraform validate
terraform plan
```

The plan must not create, replace, stop, or terminate an EC2 instance. It creates ECR and IAM resources. Review possible charges and resource-name conflicts before approving `terraform apply`.

## 2. Prepare the existing EC2

The instance needs to be running in Sydney, have Docker installed and running, have outbound internet access, and be registered as an Online Systems Manager managed node.

It also needs an IAM instance profile with `AmazonSSMManagedInstanceCore` and ECR pull permissions for this repository. Terraform creates a suitable role/profile but does not attach it automatically. Inspect the instance's current profile first; keep it if it already has the required permissions. Do not replace an existing profile without reviewing its current permissions and dependencies. If no suitable profile exists, review the Terraform output `ec2_instance_profile_arn` and attach it only after explicit approval.

## 3. Configure GitHub Actions

In repository Settings → Secrets and variables → Actions, add:

Secret:
- `AWS_ROLE_TO_ASSUME`: Terraform output `github_actions_role_arn`

Variables:
- `AWS_REGION`: `ap-southeast-2`
- `ECR_REPOSITORY`: `devops-task-manager`
- `EC2_INSTANCE_ID`: `i-059a9940de286cc42`
- `ENABLE_AWS_DEPLOYMENT`: `true`
- `ENABLE_EC2_DEPLOY`: `true`

The workflow uses GitHub OIDC; do not create long-lived AWS access-key secrets.

## 4. Deploy and verify

Deployment runs only after a push to `main` and only when the opt-in repository variable is enabled. Merge the feature branch only after CI passes and AWS prerequisites have been checked.

Initially verify from the instance through SSM Session Manager:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/metrics
```

Do not open port 8000 to the whole internet. If external access is later required, restrict the existing security group to your current public IP (/32). This demo API has no authentication or HTTPS.

## Cost and safety

Reusing the EC2 avoids launching duplicate compute, but ECR storage, EC2, EBS, public IPv4 and data transfer may still incur charges. This project does not manage or terminate the existing EC2 instance. The app uses SQLite and is a single-instance learning demo, not production-ready. Keep Terraform state private; never commit state, plans or real tfvars.