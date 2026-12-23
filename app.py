
from validator import validate_notification
from deduplication import check_duplicate
from dispatcher import dispatch_notification


def process_notification(data):

    try:

        # Step 1: Validate notification
        data = validate_notification(data)

        print("Notification validation successful!")

        # Step 2: Check duplicate notification
        is_duplicate = check_duplicate(
            data["notificationId"]
        )

        if is_duplicate:
            print("Duplicate notification detected!")
            return

        print("Duplicate check successful!")

        # Step 3: Send notification to priority queue
        dispatch_notification(data)

        print("Notification processed successfully!")

    except Exception as error:

        print("Error:", error)


if __name__ == "__main__":

    notification = {
        "notificationId": "NOTIFY007",
        "recipient": "student@example.com",
        "message": "Testing delivery status tracking.",
        "priority": "HIGH",
        "eventCategory": "ACADEMIC"
    }

    process_notification(notification)
