
import json
import time

from config import sqs, sns, SNS_TOPIC_ARN
from deduplication import (
    update_notification_status,
    update_retry_count
)

QUEUE_NAMES = [
    "HighPriorityQueue",
    "MediumPriorityQueue",
    "LowPriorityQueue"
]

DLQ_NAME = "NotificationDLQ"


def get_queue_url(queue_name):
    response = sqs.get_queue_url(QueueName=queue_name)
    return response["QueueUrl"]


def process_queue(queue_name):

    queue_url = get_queue_url(queue_name)

    messages = sqs.receive_message(
        QueueUrl=queue_url,
        MaxNumberOfMessages=1,
        WaitTimeSeconds=10
    )

    if "Messages" not in messages:
        return

    for message in messages["Messages"]:

        notification = json.loads(message["Body"])
        notification_id = notification["notificationId"]

        print("Processing:", notification_id)

        try:
            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject=f"{notification['priority']} Priority Notification",
                Message=notification["message"]
            )

            update_notification_status(notification_id, "SENT")

            sqs.delete_message(
                QueueUrl=queue_url,
                ReceiptHandle=message["ReceiptHandle"]
            )

            print("Email sent successfully!")

        except Exception as error:
            print("Notification failed:", error)

            try:
                update_retry_count(notification_id)
                print("SQS will retry this message.")
            except Exception as retry_error:
                print("Retry update failed:", retry_error)


def check_dead_letter_queue():

    dlq_url = get_queue_url(DLQ_NAME)

    messages = sqs.receive_message(
        QueueUrl=dlq_url,
        MaxNumberOfMessages=10,
        WaitTimeSeconds=5
    )

    if "Messages" not in messages:
        return

    for message in messages["Messages"]:

        notification = json.loads(message["Body"])
        notification_id = notification["notificationId"]

        print("Failed notification in DLQ:", notification_id)

        # Keep DLQ messages until their records are reviewed.
        # Do not delete existing DLQ messages automatically.


if __name__ == "__main__":

    print("NotifyX Background Worker Started")

    while True:

        for queue in QUEUE_NAMES:
            process_queue(queue)

        check_dead_letter_queue()

        time.sleep(2)
