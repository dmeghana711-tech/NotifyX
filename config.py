
import os
import boto3
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# AWS Configuration
AWS_REGION = "ap-southeast-2"

# AWS Services
sqs = boto3.client(
    "sqs",
    region_name=AWS_REGION
)

sns = boto3.client(
    "sns",
    region_name=AWS_REGION
)

dynamodb = boto3.resource(
    "dynamodb",
    region_name=AWS_REGION
)

# DynamoDB Table
TABLE_NAME = "NotificationRecords"

# SNS Topic
SNS_TOPIC_ARN = "arn:aws:sns:ap-southeast-2:570088431168:NotificationTopic"

# SQS Queue Names
HIGH_QUEUE = "HighPriorityQueue"
MEDIUM_QUEUE = "MediumPriorityQueue"
LOW_QUEUE = "LowPriorityQueue"
