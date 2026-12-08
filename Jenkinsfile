pipeline {
    agent any
    options {
        timestamps()
        disableConcurrentBuilds()
    }
    environment {
        AWS_REGION = 'ap-southeast-2'
        ECR_REPOSITORY = 'devops-task-manager'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }
    stages {
        stage('Checkout') {
            steps { checkout scm }
        }
        stage('Install, lint and test') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    python -m pip install --upgrade pip
                    pip install -r requirements-dev.txt
                    ruff check app tests
                    pytest -v --cov=app
                '''
            }
        }
        stage('Build Docker image') {
            steps {
                sh 'docker build -t devops-task-manager:${IMAGE_TAG} .'
            }
        }
        stage('Publish to Amazon ECR') {
            when { branch 'main' }
            steps {
                // Prefer an IAM role attached to the Jenkins agent; do not store long-lived AWS keys.
                sh '''
                    set -euo pipefail
                    ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
                    REGISTRY="${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
                    aws ecr get-login-password --region "${AWS_REGION}" |
                      docker login --username AWS --password-stdin "${REGISTRY}"
                    docker tag "devops-task-manager:${IMAGE_TAG}" "${REGISTRY}/${ECR_REPOSITORY}:${IMAGE_TAG}"
                    docker push "${REGISTRY}/${ECR_REPOSITORY}:${IMAGE_TAG}"
                '''
            }
        }
    }
    post {
        always { deleteDir() }
    }
}
