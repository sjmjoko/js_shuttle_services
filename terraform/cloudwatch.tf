# ── Lambda Log Groups ────────────────────────────────────────────────

resource "aws_cloudwatch_log_group" "lambda" {
  for_each = local.lambda_functions

  name              = "/aws/lambda/ndeya-${each.key}-${var.environment}"
  retention_in_days = var.log_retention_days

  tags = {
    Name = "ndeya-${each.key}-${var.environment}"
  }
}
