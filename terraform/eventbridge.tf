# ── EventBridge custom event bus ─────────────────────────────────────

resource "aws_cloudwatch_event_bus" "booking_events" {
  name = "ndeya-cape-explore-events-${var.environment}"

  tags = {
    Name = "ndeya-cape-explore-events-${var.environment}"
  }
}

# ── Rule: BOOKING_CREATED → Lambda (email) ──────────────────────────

resource "aws_cloudwatch_event_rule" "booking_created" {
  name           = "ndeya-booking-created-${var.environment}"
  event_bus_name = aws_cloudwatch_event_bus.booking_events.name
  description    = "Route BOOKING_CREATED events to confirmation email handler"

  event_pattern = jsonencode({
    source      = ["ndeya.cape-explore"]
    detail-type = ["BOOKING_CREATED"]
  })

  tags = {
    Name = "ndeya-booking-created-${var.environment}"
  }
}

resource "aws_cloudwatch_event_target" "booking_created_lambda" {
  rule           = aws_cloudwatch_event_rule.booking_created.name
  event_bus_name = aws_cloudwatch_event_bus.booking_events.name
  target_id      = "on-booking-created"
  arn            = aws_lambda_function.fn["on_booking_created"].arn
}

resource "aws_lambda_permission" "eventbridge_booking_created" {
  statement_id  = "AllowEventBridgeInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.fn["on_booking_created"].function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.booking_created.arn
}

# ── Rule: BOOKING_STATUS_CHANGED → Lambda (email) ──────────────────

resource "aws_cloudwatch_event_rule" "booking_status_changed" {
  name           = "ndeya-booking-status-changed-${var.environment}"
  event_bus_name = aws_cloudwatch_event_bus.booking_events.name
  description    = "Route BOOKING_STATUS_CHANGED events to status email handler"

  event_pattern = jsonencode({
    source      = ["ndeya.cape-explore"]
    detail-type = ["BOOKING_STATUS_CHANGED"]
  })

  tags = {
    Name = "ndeya-booking-status-changed-${var.environment}"
  }
}

resource "aws_cloudwatch_event_target" "booking_status_changed_lambda" {
  rule           = aws_cloudwatch_event_rule.booking_status_changed.name
  event_bus_name = aws_cloudwatch_event_bus.booking_events.name
  target_id      = "on-booking-status-changed"
  arn            = aws_lambda_function.fn["on_booking_status_changed"].arn
}

resource "aws_lambda_permission" "eventbridge_booking_status_changed" {
  statement_id  = "AllowEventBridgeInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.fn["on_booking_status_changed"].function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.booking_status_changed.arn
}

# ── Rule: All events → SQS notification queue ──────────────────────

resource "aws_cloudwatch_event_rule" "all_booking_events" {
  name           = "ndeya-all-booking-events-${var.environment}"
  event_bus_name = aws_cloudwatch_event_bus.booking_events.name
  description    = "Route all booking events to SQS notification queue"

  event_pattern = jsonencode({
    source = ["ndeya.cape-explore"]
  })

  tags = {
    Name = "ndeya-all-booking-events-${var.environment}"
  }
}

resource "aws_cloudwatch_event_target" "all_events_sqs" {
  rule           = aws_cloudwatch_event_rule.all_booking_events.name
  event_bus_name = aws_cloudwatch_event_bus.booking_events.name
  target_id      = "notification-queue"
  arn            = aws_sqs_queue.notification.arn
}

# ── CloudWatch Log Group for event debugging ─────────────────────────

resource "aws_cloudwatch_log_group" "booking_events" {
  name              = "/aws/events/ndeya-booking-events-${var.environment}"
  retention_in_days = var.log_retention_days

  tags = {
    Name = "ndeya-booking-events-${var.environment}"
  }
}

resource "aws_cloudwatch_event_rule" "events_log" {
  name           = "ndeya-events-log-${var.environment}"
  event_bus_name = aws_cloudwatch_event_bus.booking_events.name
  description    = "Log all events for debugging"

  event_pattern = jsonencode({
    source = ["ndeya.cape-explore"]
  })

  tags = {
    Name = "ndeya-events-log-${var.environment}"
  }
}

resource "aws_cloudwatch_event_target" "events_log" {
  rule           = aws_cloudwatch_event_rule.events_log.name
  event_bus_name = aws_cloudwatch_event_bus.booking_events.name
  target_id      = "cloudwatch-logs"
  arn            = aws_cloudwatch_log_group.booking_events.arn
}

resource "aws_cloudwatch_log_resource_policy" "eventbridge_logs" {
  policy_name = "ndeya-eventbridge-logs-${var.environment}"
  policy_document = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = ["events.amazonaws.com", "delivery.logs.amazonaws.com"]
        }
        Action = [
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "${aws_cloudwatch_log_group.booking_events.arn}:*"
      }
    ]
  })
}
