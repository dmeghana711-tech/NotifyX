
import time
import uuid
from botocore.exceptions import ClientError
from config import dynamodb, TABLE_NAME

# DynamoDB tables
table = dynamodb.Table(TABLE_NAME)
duplicate_table = dynamodb.Table("DuplicateAlerts")


def check_duplicate(notification_id, notification_data=None, window_seconds=300):

    current_time = int(time.time())
    expiry_time = current_time + window_seconds

    item = {
        "notificationId": notification_id,
        "status": "RECEIVED",
        "createdAt": current_time,
        "expiresAt": expiry_time,
        "retryCount": 0
    }

    if notification_data:
        item.update({
            "recipient": notification_data.get("recipient", ""),
            "message": notification_data.get("message", ""),
            "priority": notification_data.get("priority", "").upper(),
            "eventCategory": notification_data.get("eventCategory", "")
        })

    try:
        table.put_item(
            Item=item,
            ConditionExpression=(
                "attribute_not_exists(notificationId) OR expiresAt <= :now"
            ),
            ExpressionAttributeValues={
                ":now": current_time
            }
        )

        return False

    except ClientError as error:

        if error.response["Error"]["Code"] == "ConditionalCheckFailedException":

            duplicate_record = {
                "duplicateEventId": str(uuid.uuid4()),
                "notificationId": notification_id,
                "detectedAt": current_time,
                "reason": "Duplicate notification ID",
                "result": "BLOCKED"
            }

            if notification_data:
                duplicate_record.update({
                    "recipient": notification_data.get("recipient", ""),
                    "message": notification_data.get("message", ""),
                    "priority": notification_data.get("priority", "").upper(),
                    "eventCategory": notification_data.get("eventCategory", "")
                })

            try:
                duplicate_table.put_item(Item=duplicate_record)
                print("Duplicate event recorded:", notification_id)

            except Exception as log_error:
                print("Duplicate logging failed:", log_error)

            return True

        raise


def update_notification_status(notification_id, status):

    table.update_item(
        Key={"notificationId": notification_id},
        UpdateExpression="SET #s = :status",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":status": status}
    )

    print(f"Notification status updated to: {status}")


def update_retry_count(notification_id):

    response = table.update_item(
        Key={"notificationId": notification_id},
        UpdateExpression="ADD retryCount :inc",
        ExpressionAttributeValues={":inc": 1},
        ReturnValues="UPDATED_NEW"
    )

    retry_count = response["Attributes"]["retryCount"]

    print("Retry count:", retry_count)

    return retry_count
