
import json

from config import sqs
from deduplication import update_notification_status


QUEUE_NAMES = {
    "HIGH": "HighPriorityQueue",
    "MEDIUM": "MediumPriorityQueue",
    "LOW": "LowPriorityQueue"
}


def dispatch_notification(data):

    priority = data["priority"]

    # Select queue based on priority
    queue_name = QUEUE_NAMES[priority]

    # Get SQS Queue URL
    response = sqs.get_queue_url(
        QueueName=queue_name
    )

    queue_url = response["QueueUrl"]

    # Send notification to SQS
    sqs.send_message(
        QueueUrl=queue_url,
        MessageBody=json.dumps(data)
    )

    # Update notification status in DynamoDB
    update_notification_status(
        data["notificationId"],
        "QUEUED"
    )

    print(f"Notification sent to {queue_name}")

    return True
