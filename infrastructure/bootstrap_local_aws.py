"""Bootstrap DynamoDB tables, S3 bucket, and SNS topic in LocalStack or local Moto AWS emulator."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.services.dynamodb_adapter import DynamoDBRepository
from backend.services.seed_service import seed_demo_data_if_empty
from backend.utils.config import load_settings


def ensure_local_aws_resources() -> dict[str, str]:
    settings = load_settings()
    endpoint = settings.aws_endpoint_url or os.getenv("AWS_ENDPOINT_URL", "http://127.0.0.1:4566")
    region = settings.aws_region
    prefix = settings.dynamodb_table_prefix
    bucket = settings.s3_bucket_name or f"{prefix}-media-local"

    common = {
        "region_name": region,
        "endpoint_url": endpoint,
        "aws_access_key_id": os.getenv("AWS_ACCESS_KEY_ID", "test"),
        "aws_secret_access_key": os.getenv("AWS_SECRET_ACCESS_KEY", "test"),
    }

    ddb = boto3.client("dynamodb", **common)
    existing_tables = set(ddb.list_tables().get("TableNames", []))

    table_defs = [
        {
            "TableName": f"{prefix}-users",
            "AttributeDefinitions": [
                {"AttributeName": "user_id", "AttributeType": "S"},
                {"AttributeName": "email", "AttributeType": "S"},
            ],
            "KeySchema": [{"AttributeName": "user_id", "KeyType": "HASH"}],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "email-index",
                    "KeySchema": [{"AttributeName": "email", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
        },
        {
            "TableName": f"{prefix}-donations",
            "AttributeDefinitions": [
                {"AttributeName": "donation_id", "AttributeType": "S"},
                {"AttributeName": "donor_id", "AttributeType": "S"},
                {"AttributeName": "created_at", "AttributeType": "S"},
            ],
            "KeySchema": [{"AttributeName": "donation_id", "KeyType": "HASH"}],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "donor-created-index",
                    "KeySchema": [
                        {"AttributeName": "donor_id", "KeyType": "HASH"},
                        {"AttributeName": "created_at", "KeyType": "RANGE"},
                    ],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
        },
        {
            "TableName": f"{prefix}-requests",
            "AttributeDefinitions": [
                {"AttributeName": "request_id", "AttributeType": "S"},
                {"AttributeName": "shelter_id", "AttributeType": "S"},
                {"AttributeName": "created_at", "AttributeType": "S"},
            ],
            "KeySchema": [{"AttributeName": "request_id", "KeyType": "HASH"}],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "shelter-created-index",
                    "KeySchema": [
                        {"AttributeName": "shelter_id", "KeyType": "HASH"},
                        {"AttributeName": "created_at", "KeyType": "RANGE"},
                    ],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
        },
        {
            "TableName": f"{prefix}-matches",
            "AttributeDefinitions": [
                {"AttributeName": "match_id", "AttributeType": "S"},
                {"AttributeName": "donation_id", "AttributeType": "S"},
                {"AttributeName": "request_id", "AttributeType": "S"},
            ],
            "KeySchema": [{"AttributeName": "match_id", "KeyType": "HASH"}],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "donation-index",
                    "KeySchema": [{"AttributeName": "donation_id", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                },
                {
                    "IndexName": "request-index",
                    "KeySchema": [{"AttributeName": "request_id", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                },
            ],
        },
        {
            "TableName": f"{prefix}-assignments",
            "AttributeDefinitions": [
                {"AttributeName": "assignment_id", "AttributeType": "S"},
                {"AttributeName": "volunteer_id", "AttributeType": "S"},
                {"AttributeName": "match_id", "AttributeType": "S"},
            ],
            "KeySchema": [{"AttributeName": "assignment_id", "KeyType": "HASH"}],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "volunteer-index",
                    "KeySchema": [{"AttributeName": "volunteer_id", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                },
                {
                    "IndexName": "match-index",
                    "KeySchema": [{"AttributeName": "match_id", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                },
            ],
        },
        {
            "TableName": f"{prefix}-notifications",
            "AttributeDefinitions": [
                {"AttributeName": "notification_id", "AttributeType": "S"},
                {"AttributeName": "user_id", "AttributeType": "S"},
                {"AttributeName": "created_at", "AttributeType": "S"},
            ],
            "KeySchema": [{"AttributeName": "notification_id", "KeyType": "HASH"}],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "user-created-index",
                    "KeySchema": [
                        {"AttributeName": "user_id", "KeyType": "HASH"},
                        {"AttributeName": "created_at", "KeyType": "RANGE"},
                    ],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
        },
        {
            "TableName": f"{prefix}-audit-logs",
            "AttributeDefinitions": [{"AttributeName": "log_id", "AttributeType": "S"}],
            "KeySchema": [{"AttributeName": "log_id", "KeyType": "HASH"}],
        },
        {
            "TableName": f"{prefix}-contact-messages",
            "AttributeDefinitions": [{"AttributeName": "message_id", "AttributeType": "S"}],
            "KeySchema": [{"AttributeName": "message_id", "KeyType": "HASH"}],
        },
    ]

    for tdef in table_defs:
        if tdef["TableName"] not in existing_tables:
            ddb.create_table(**tdef, BillingMode="PAY_PER_REQUEST")

    s3 = boto3.client("s3", **common)
    try:
        s3.head_bucket(Bucket=bucket)
    except ClientError:
        if region == "us-east-1":
            s3.create_bucket(Bucket=bucket)
        else:
            s3.create_bucket(
                Bucket=bucket,
                CreateBucketConfiguration={"LocationConstraint": region},
            )

    sns = boto3.client("sns", **common)
    topic = sns.create_topic(Name=f"{prefix}-events")
    topic_arn = topic["TopicArn"]

    repo = DynamoDBRepository(region=region, table_prefix=prefix, endpoint_url=endpoint)
    seeded = seed_demo_data_if_empty(repo)

    return {
        "endpoint_url": endpoint,
        "region": region,
        "dynamodb_prefix": prefix,
        "s3_bucket": bucket,
        "sns_topic_arn": topic_arn,
        "seeded": str(seeded),
    }


if __name__ == "__main__":
    info = ensure_local_aws_resources()
    for k, v in info.items():
        print(f"{k}={v}")
