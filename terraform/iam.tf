# ── Lambda Execution Role ─────────────────────────────────────────────

resource "aws_iam_role" "lambda_role" {
  name = "ndeya-cape-explore-lambda-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })

  tags = {
    Name = "ndeya-cape-explore-lambda-${var.environment}"
  }
}

# ── CloudWatch Logs policy ───────────────────────────────────────────

resource "aws_iam_role_policy" "lambda_logging" {
  name = "ndeya-lambda-logging-${var.environment}"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:${var.aws_region}:${var.aws_account_id}:*"
      }
    ]
  })
}

# ── X-Ray tracing policy ────────────────────────────────────────────

resource "aws_iam_role_policy" "lambda_xray" {
  name = "ndeya-lambda-xray-${var.environment}"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "xray:PutTraceSegments",
          "xray:PutTelemetryRecords"
        ]
        Resource = "*"
      }
    ]
  })
}

# ── DynamoDB policy ──────────────────────────────────────────────────

resource "aws_iam_role_policy" "lambda_dynamodb" {
  name = "ndeya-lambda-dynamodb-${var.environment}"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:PutItem",
          "dynamodb:UpdateItem",
          "dynamodb:DeleteItem",
          "dynamodb:Query",
          "dynamodb:Scan"
        ]
        Resource = [
          aws_dynamodb_table.main.arn,
          "${aws_dynamodb_table.main.arn}/index/*"
        ]
      }
    ]
  })
}

# ── EventBridge policy ───────────────────────────────────────────────

resource "aws_iam_role_policy" "lambda_eventbridge" {
  name = "ndeya-lambda-eventbridge-${var.environment}"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "events:PutEvents"
        ]
        Resource = "arn:aws:events:${var.aws_region}:${var.aws_account_id}:event-bus/ndeya-cape-explore-events-${var.environment}"
      }
    ]
  })
}

# ── SES policy ───────────────────────────────────────────────────────

resource "aws_iam_role_policy" "lambda_ses" {
  name = "ndeya-lambda-ses-${var.environment}"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "ses:SendEmail",
          "ses:SendRawEmail"
        ]
        Resource = "*"
      }
    ]
  })
}
