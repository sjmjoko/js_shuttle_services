# ── Notification DLQ ─────────────────────────────────────────────────

resource "aws_sqs_queue" "notification_dlq" {
  name                      = "ndeya-notification-dlq-${var.environment}"
  message_retention_seconds = 1209600 # 14 days

  tags = {
    Name = "ndeya-notification-dlq-${var.environment}"
  }
}

# ── Notification Queue ───────────────────────────────────────────────

resource "aws_sqs_queue" "notification" {
  name                       = "ndeya-notification-queue-${var.environment}"
  visibility_timeout_seconds = 60
  message_retention_seconds  = 345600 # 4 days

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.notification_dlq.arn
    maxReceiveCount     = 3
  })

  tags = {
    Name = "ndeya-notification-queue-${var.environment}"
  }
}

# ── Allow EventBridge to send to SQS ─────────────────────────────────

resource "aws_sqs_queue_policy" "notification" {
  queue_url = aws_sqs_queue.notification.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "events.amazonaws.com"
        }
        Action   = "sqs:SendMessage"
        Resource = aws_sqs_queue.notification.arn
        Condition = {
          ArnEquals = {
            "aws:SourceArn" = aws_cloudwatch_event_rule.all_booking_events.arn
          }
        }
      }
    ]
  })
}
