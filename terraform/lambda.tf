# ── Lambda dependency layer ──────────────────────────────────────────

resource "null_resource" "pip_install" {
  triggers = {
    requirements = filemd5("${path.module}/../requirements.txt")
  }

  provisioner "local-exec" {
    command = <<-EOT
      rm -rf ${path.module}/packages/layer
      mkdir -p ${path.module}/packages/layer/python
      pip3 install -r ${path.module}/../requirements.txt \
        --target ${path.module}/packages/layer/python \
        --platform manylinux2014_aarch64 \
        --implementation cp \
        --python-version 3.12 \
        --only-binary=:all: \
        --quiet
    EOT
  }
}

data "archive_file" "layer_zip" {
  type        = "zip"
  source_dir  = "${path.module}/packages/layer"
  output_path = "${path.module}/packages/layer.zip"

  depends_on = [null_resource.pip_install]
}

resource "aws_lambda_layer_version" "deps" {
  layer_name               = "ndeya-deps-${var.environment}"
  filename                 = data.archive_file.layer_zip.output_path
  source_code_hash         = data.archive_file.layer_zip.output_base64sha256
  compatible_runtimes      = ["python3.12"]
  compatible_architectures = ["arm64"]
}

# ── Lambda source ZIP ───────────────────────────────────────────────

data "archive_file" "source_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../src"
  output_path = "${path.module}/packages/source.zip"
}

# ── Lambda functions (for_each) ─────────────────────────────────────

locals {
  lambda_functions = {
    # Attractions (public)
    list_attractions = {
      handler = "handlers.list_attractions.handler"
      memory  = 128
      timeout = 10
    }
    get_attraction = {
      handler = "handlers.get_attraction.handler"
      memory  = 128
      timeout = 10
    }
    # Pricing (public)
    calculate_price = {
      handler = "handlers.calculate_price.handler"
      memory  = 256
      timeout = 15
    }
    get_pricing_config = {
      handler = "handlers.get_pricing_config.handler"
      memory  = 128
      timeout = 10
    }
    update_pricing_config = {
      handler = "handlers.update_pricing_config.handler"
      memory  = 256
      timeout = 15
    }
    # Availability (public)
    check_availability = {
      handler = "handlers.check_availability.handler"
      memory  = 256
      timeout = 15
    }
    # Bookings (authenticated)
    create_booking = {
      handler = "handlers.create_booking.handler"
      memory  = 512
      timeout = 30
    }
    get_booking = {
      handler = "handlers.get_booking.handler"
      memory  = 128
      timeout = 10
    }
    list_bookings = {
      handler = "handlers.list_bookings.handler"
      memory  = 256
      timeout = 15
    }
    update_booking_status = {
      handler = "handlers.update_booking_status.handler"
      memory  = 256
      timeout = 30
    }
    cancel_booking = {
      handler = "handlers.cancel_booking.handler"
      memory  = 256
      timeout = 30
    }
    # Event handlers
    on_booking_created = {
      handler = "handlers.on_booking_created.handler"
      memory  = 256
      timeout = 30
    }
    on_booking_status_changed = {
      handler = "handlers.on_booking_status_changed.handler"
      memory  = 256
      timeout = 30
    }
  }
}

resource "aws_lambda_function" "fn" {
  for_each = local.lambda_functions

  function_name    = "ndeya-${each.key}-${var.environment}"
  role             = aws_iam_role.lambda_role.arn
  handler          = each.value.handler
  runtime          = "python3.12"
  architectures    = ["arm64"]
  memory_size      = each.value.memory
  timeout          = each.value.timeout
  filename         = data.archive_file.source_zip.output_path
  source_code_hash = data.archive_file.source_zip.output_base64sha256
  layers           = [aws_lambda_layer_version.deps.arn]

  environment {
    variables = {
      ENVIRONMENT                  = var.environment
      DYNAMODB_TABLE               = aws_dynamodb_table.main.name
      LOG_LEVEL                    = var.lambda_log_level
      POWERTOOLS_SERVICE_NAME      = "ndeya-cape-explore"
      POWERTOOLS_METRICS_NAMESPACE = "Ndeya/CapeExplore"
      EVENT_BUS_NAME               = "ndeya-cape-explore-events-${var.environment}"
      SES_SENDER_EMAIL             = var.ses_sender_email
      WHATSAPP_PHONE_NUMBER_ID     = var.whatsapp_phone_number_id
      WHATSAPP_ACCESS_TOKEN        = var.whatsapp_access_token
      ADMIN_WHATSAPP_NUMBER        = var.admin_whatsapp_number
    }
  }

  tracing_config {
    mode = "Active"
  }

  depends_on = [
    aws_iam_role_policy.lambda_logging,
    aws_cloudwatch_log_group.lambda,
  ]

  tags = {
    Name = "ndeya-${each.key}-${var.environment}"
  }
}
