# Blanket Run — AWS Account & Service Setup Guide

This guide explains how to connect Blanket Run to real AWS services once you have an AWS account and the AWS CLI / SAM CLI installed.

## Prerequisites
- AWS Account with IAM permissions to deploy CloudFormation/SAM stacks
- [AWS CLI v2](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
- [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html)
- Node.js 20+ and Python 3.12+

## Step 1: Configure AWS CLI Credentials (Never commit keys)
```bash
aws configure
```
Provide your IAM user Access Key ID, Secret Access Key, and preferred region (e.g. `us-east-1`).

## Step 2: Deploy Infrastructure via AWS SAM
The template at `infrastructure/template.yaml` provisions:
1. **Amazon Cognito**: User Pool (`donor`, `shelter`, `volunteer`, `admin` groups) + Web App Client
2. **Amazon DynamoDB**: 8 tables with PAY_PER_REQUEST billing, SSE encryption, PITR, and GSIs
3. **Amazon S3**: Private AES-256 encrypted bucket with public access blocked
4. **Amazon SNS**: Event notifications topic
5. **Amazon API Gateway + AWS Lambda + CloudWatch Logs**: Unified REST API with least-privilege IAM policies

Deploy with:
```bash
sam build --template-file infrastructure/template.yaml
sam deploy --guided --stack-name blanket-run-dev
```

## Step 3: Seed an Initial Admin User in Cognito & DynamoDB
Public registration forbids creating `admin` accounts for security. After deployment:
1. Create an admin user in Cognito via AWS Console or CLI (`aws cognito-idp admin-create-user`) and add them to the `admin` group (`aws cognito-idp admin-add-user-to-group`).
2. Insert the corresponding profile item into `blanket-run-dev-users` with `"role": "admin"` and `"account_status": "active"`.

## Step 4: Subscribe Email/SMS Endpoints to SNS (Optional)
In the AWS SNS console, open the `blanket-run-dev-events` topic output by SAM and create an Email or SMS subscription for operations alerts.
