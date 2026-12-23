# NotifyX

NotifyX is a Python and Flask-based priority notification system that validates notifications, blocks duplicate notification IDs, routes messages to AWS SQS priority queues, publishes notifications through AWS SNS, and records delivery status in Amazon DynamoDB.

## Features

- Flask web dashboard
- Notification validation
- Duplicate notification detection
- Priority routing for High, Medium, and Low notifications
- AWS SQS message queues
- AWS SNS publication
- AWS DynamoDB status and retry tracking
- Dead-letter queue monitoring
- Notification history, analytics, queue, and tracking views

## Technology

- Python
- Flask
- AWS Boto3
- Amazon DynamoDB
- Amazon SQS
- Amazon SNS
- HTML, CSS, and JavaScript

## AWS Resources

The application is currently configured for the `ap-southeast-2` region.

Create or update the following AWS resources:

| Resource | Name |
|---|---|
| DynamoDB table | `NotificationRecords` |
| DynamoDB table | `DuplicateAlerts` |
| SQS high-priority queue | `HighPriorityQueue` |
| SQS medium-priority queue | `MediumPriorityQueue` |
| SQS low-priority queue | `LowPriorityQueue` |
| SQS dead-letter queue | `NotificationDLQ` |
| SNS topic | `NotificationTopic` |

The SNS topic ARN and AWS region are set in `config.py`.

The AWS IAM principal running the application and worker must have permission to:

- Read and write the DynamoDB tables
- Send and receive SQS messages
- Publish to the SNS topic
- Inspect queue URLs and queue status

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/dmeghana711-tech/NotifyX.git
   cd NotifyX
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   ```

   Windows:

   ```bash
   venv\Scripts\activate
   ```

3. Install the required packages:

   ```bash
   pip install flask boto3 python-dotenv
   ```

4. Configure AWS credentials using AWS CLI, environment variables, or an assigned AWS role:

   ```bash
   aws configure
   ```

5. Ensure the AWS resources listed above exist and that `config.py` matches your AWS account, region, and SNS topic ARN.

## Running the Application

Start the Flask web application:

```bash
python web_app.py
```

Open `http://127.0.0.1:5000` in a browser.

Start the background worker in a separate terminal:

```bash
python worker.py
```

The worker continuously polls the three priority queues and the dead-letter queue.

## Main Pages

- `/` - Dashboard overview
- `/send` - Send a notification
- `/history` - Notification history
- `/queues` - Queued notifications by priority
- `/duplicates` - Blocked duplicate notifications
- `/tracking` - Delivery status tracking
- `/analytics` - Notification analytics
- `/settings` - Application settings

## Notification Flow

1. The notification is submitted through the web interface or `process_notification`.
2. `validator.py` validates the notification fields.
3. `deduplication.py` checks whether the notification ID is already active.
4. `dispatcher.py` sends the notification to the SQS queue matching its priority.
5. DynamoDB stores the notification as `QUEUED`.
6. `worker.py` reads messages from the priority queues.
7. The worker publishes the message through SNS and updates the status to `SENT`.
8. Failed processing updates the notification retry count.

## Project Structure

```text
NotifyX/
|-- app.py
|-- config.py
|-- deduplication.py
|-- dispatcher.py
|-- validator.py
|-- web_app.py
|-- worker.py
|-- static/
|   |-- css/
|   `-- js/
`-- templates/
```

## Security

Do not commit AWS access keys or secrets. Use AWS CLI profiles, environment variables, or IAM roles instead.
