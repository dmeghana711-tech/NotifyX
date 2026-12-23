
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash
)

from validator import validate_notification
from deduplication import check_duplicate, table, duplicate_table
from dispatcher import dispatch_notification
import uuid

app = Flask(__name__)
app.secret_key = "notifyx-local-development-key"


def get_notifications():
    response = table.scan()
    items = response.get("Items", [])

    while "LastEvaluatedKey" in response:
        response = table.scan(
            ExclusiveStartKey=response["LastEvaluatedKey"]
        )
        items.extend(response.get("Items", []))

    items.sort(
        key=lambda x: int(x.get("createdAt", 0)),
        reverse=True
    )

    return items


def get_statistics(notifications):
    return {
        "total": len(notifications),
        "sent": sum(1 for n in notifications if n.get("status") == "SENT"),
        "failed": sum(1 for n in notifications if n.get("status") == "FAILED"),
        "queued": sum(1 for n in notifications if n.get("status") == "QUEUED"),
        "received": sum(1 for n in notifications if n.get("status") == "RECEIVED")
    }


# 1. OVERVIEW
@app.route("/")
def home():
    notifications = get_notifications()

    return render_template(
        "dashboard.html",
        active_page="dashboard",
        notifications=notifications[:8],
        stats=get_statistics(notifications)
    )


# 2. SEND NOTIFICATION PAGE
@app.route("/send")
def send_page():
    return render_template(
        "send.html",
        active_page="send"
    )


# SEND NOTIFICATION ACTION
@app.route("/send-notification", methods=["POST"])
def send_notification():

    data = {
        "notificationId": (
            request.form.get("notificationId", "").strip()
            or "NOTIFY-" + uuid.uuid4().hex[:8].upper()
        ),
        "recipient": request.form.get("recipient", "").strip(),
        "message": request.form.get("message", "").strip(),
        "priority": request.form.get("priority", "").upper(),
        "eventCategory": request.form.get(
            "eventCategory", "GENERAL"
        ).strip()
    }

    try:
        data = validate_notification(data)

        is_duplicate = check_duplicate(
            data["notificationId"], data
        )

        if is_duplicate:
            flash("Duplicate notification detected!", "error")
            return redirect(url_for("send_page"))

        dispatch_notification(data)

        flash(
            f"Notification {data['notificationId']} added to the queue!",
            "success"
        )

    except Exception as error:
        flash(str(error), "error")

    return redirect(url_for("send_page"))


# 3. NOTIFICATION HISTORY
@app.route("/history")
def history_page():
    notifications = get_notifications()

    return render_template(
        "history.html",
        active_page="history",
        notifications=notifications
    )


# 4. PRIORITY QUEUES
@app.route("/queues")
def queues_page():
    notifications = get_notifications()

    queues = {
        "HIGH": [],
        "MEDIUM": [],
        "LOW": []
    }

    for notification in notifications:
        priority = notification.get("priority", "").upper()

        if priority in queues:
            if notification.get("status") == "QUEUED":
                queues[priority].append(notification)

    return render_template(
        "queues.html",
        active_page="queues",
        queues=queues
    )


# 5. DUPLICATE ALERTS
# 5. DUPLICATE ALERTS
@app.route("/duplicates")
def duplicates_page():

    response = duplicate_table.scan()
    duplicates = response.get("Items", [])

    while "LastEvaluatedKey" in response:
        response = duplicate_table.scan(
            ExclusiveStartKey=response["LastEvaluatedKey"]
        )
        duplicates.extend(response.get("Items", []))

    duplicates.sort(
        key=lambda x: int(x.get("detectedAt", 0)),
        reverse=True
    )

    return render_template(
        "duplicates.html",
        active_page="duplicates",
        duplicate_count=len(duplicates),
        duplicates=duplicates
    )


# 6. DELIVERY TRACKING
@app.route("/tracking")
def tracking_page():
    notifications = get_notifications()

    return render_template(
        "tracking.html",
        active_page="tracking",
        notifications=notifications
    )


# 7. ANALYTICS
@app.route("/analytics")
def analytics_page():
    notifications = get_notifications()
    stats = get_statistics(notifications)

    priority_stats = {
        "HIGH": sum(
            1 for n in notifications
            if n.get("priority") == "HIGH"
        ),
        "MEDIUM": sum(
            1 for n in notifications
            if n.get("priority") == "MEDIUM"
        ),
        "LOW": sum(
            1 for n in notifications
            if n.get("priority") == "LOW"
        )
    }

    return render_template(
        "analytics.html",
        active_page="analytics",
        stats=stats,
        priority_stats=priority_stats
    )


# 8. SETTINGS
@app.route("/settings")
def settings_page():
    return render_template(
        "settings.html",
        active_page="settings"
    )


if __name__ == "__main__":
    app.run(debug=True)
