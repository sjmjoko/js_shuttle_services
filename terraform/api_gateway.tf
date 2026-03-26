# ── REST API ─────────────────────────────────────────────────────────

resource "aws_api_gateway_rest_api" "api" {
  name        = "ndeya-cape-explore-api-${var.environment}"
  description = "Ndeya Cape Explore API (${var.environment})"

  endpoint_configuration {
    types = ["REGIONAL"]
  }

  tags = {
    Name = "ndeya-cape-explore-api-${var.environment}"
  }
}

# ── /v1.0 base resource ─────────────────────────────────────────────

resource "aws_api_gateway_resource" "v1" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_rest_api.api.root_resource_id
  path_part   = "v1.0"
}

# ══════════════════════════════════════════════════════════════════════
# Attractions (public, no auth)
# ══════════════════════════════════════════════════════════════════════

resource "aws_api_gateway_resource" "attractions" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_resource.v1.id
  path_part   = "attractions"
}

resource "aws_api_gateway_resource" "attraction_id" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_resource.attractions.id
  path_part   = "{attractionId}"
}

# GET /v1.0/attractions
resource "aws_api_gateway_method" "list_attractions" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = aws_api_gateway_resource.attractions.id
  http_method   = "GET"
  authorization = "NONE"
}

resource "aws_api_gateway_integration" "list_attractions" {
  rest_api_id             = aws_api_gateway_rest_api.api.id
  resource_id             = aws_api_gateway_resource.attractions.id
  http_method             = aws_api_gateway_method.list_attractions.http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"
  uri                     = aws_lambda_function.fn["list_attractions"].invoke_arn
}

# GET /v1.0/attractions/{attractionId}
resource "aws_api_gateway_method" "get_attraction" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = aws_api_gateway_resource.attraction_id.id
  http_method   = "GET"
  authorization = "NONE"
}

resource "aws_api_gateway_integration" "get_attraction" {
  rest_api_id             = aws_api_gateway_rest_api.api.id
  resource_id             = aws_api_gateway_resource.attraction_id.id
  http_method             = aws_api_gateway_method.get_attraction.http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"
  uri                     = aws_lambda_function.fn["get_attraction"].invoke_arn
}

# ══════════════════════════════════════════════════════════════════════
# Pricing
# ══════════════════════════════════════════════════════════════════════

resource "aws_api_gateway_resource" "pricing" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_resource.v1.id
  path_part   = "pricing"
}

resource "aws_api_gateway_resource" "pricing_calculate" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_resource.pricing.id
  path_part   = "calculate"
}

resource "aws_api_gateway_resource" "pricing_config" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_resource.pricing.id
  path_part   = "config"
}

# POST /v1.0/pricing/calculate (public)
resource "aws_api_gateway_method" "calculate_price" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = aws_api_gateway_resource.pricing_calculate.id
  http_method   = "POST"
  authorization = "NONE"
}

resource "aws_api_gateway_integration" "calculate_price" {
  rest_api_id             = aws_api_gateway_rest_api.api.id
  resource_id             = aws_api_gateway_resource.pricing_calculate.id
  http_method             = aws_api_gateway_method.calculate_price.http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"
  uri                     = aws_lambda_function.fn["calculate_price"].invoke_arn
}

# GET /v1.0/pricing/config (admin)
resource "aws_api_gateway_method" "get_pricing_config" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = aws_api_gateway_resource.pricing_config.id
  http_method   = "GET"
  authorization = "COGNITO_USER_POOLS"
  authorizer_id = aws_api_gateway_authorizer.cognito.id
}

resource "aws_api_gateway_integration" "get_pricing_config" {
  rest_api_id             = aws_api_gateway_rest_api.api.id
  resource_id             = aws_api_gateway_resource.pricing_config.id
  http_method             = aws_api_gateway_method.get_pricing_config.http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"
  uri                     = aws_lambda_function.fn["get_pricing_config"].invoke_arn
}

# PUT /v1.0/pricing/config (admin)
resource "aws_api_gateway_method" "update_pricing_config" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = aws_api_gateway_resource.pricing_config.id
  http_method   = "PUT"
  authorization = "COGNITO_USER_POOLS"
  authorizer_id = aws_api_gateway_authorizer.cognito.id
}

resource "aws_api_gateway_integration" "update_pricing_config" {
  rest_api_id             = aws_api_gateway_rest_api.api.id
  resource_id             = aws_api_gateway_resource.pricing_config.id
  http_method             = aws_api_gateway_method.update_pricing_config.http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"
  uri                     = aws_lambda_function.fn["update_pricing_config"].invoke_arn
}

# ══════════════════════════════════════════════════════════════════════
# Availability
# ══════════════════════════════════════════════════════════════════════

resource "aws_api_gateway_resource" "availability" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_resource.v1.id
  path_part   = "availability"
}

resource "aws_api_gateway_resource" "availability_check" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_resource.availability.id
  path_part   = "check"
}

# POST /v1.0/availability/check (public)
resource "aws_api_gateway_method" "check_availability" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = aws_api_gateway_resource.availability_check.id
  http_method   = "POST"
  authorization = "NONE"
}

resource "aws_api_gateway_integration" "check_availability" {
  rest_api_id             = aws_api_gateway_rest_api.api.id
  resource_id             = aws_api_gateway_resource.availability_check.id
  http_method             = aws_api_gateway_method.check_availability.http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"
  uri                     = aws_lambda_function.fn["check_availability"].invoke_arn
}

# ══════════════════════════════════════════════════════════════════════
# Bookings (Cognito-protected)
# ══════════════════════════════════════════════════════════════════════

resource "aws_api_gateway_resource" "bookings" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_resource.v1.id
  path_part   = "bookings"
}

resource "aws_api_gateway_resource" "booking_id" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_resource.bookings.id
  path_part   = "{bookingId}"
}

resource "aws_api_gateway_resource" "booking_status" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_resource.booking_id.id
  path_part   = "status"
}

resource "aws_api_gateway_resource" "booking_cancel" {
  rest_api_id = aws_api_gateway_rest_api.api.id
  parent_id   = aws_api_gateway_resource.booking_id.id
  path_part   = "cancel"
}

# POST /v1.0/bookings (public — no auth, admin negotiates price via WhatsApp)
resource "aws_api_gateway_method" "create_booking" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = aws_api_gateway_resource.bookings.id
  http_method   = "POST"
  authorization = "NONE"
}

resource "aws_api_gateway_integration" "create_booking" {
  rest_api_id             = aws_api_gateway_rest_api.api.id
  resource_id             = aws_api_gateway_resource.bookings.id
  http_method             = aws_api_gateway_method.create_booking.http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"
  uri                     = aws_lambda_function.fn["create_booking"].invoke_arn
}

# GET /v1.0/bookings
resource "aws_api_gateway_method" "list_bookings" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = aws_api_gateway_resource.bookings.id
  http_method   = "GET"
  authorization = "COGNITO_USER_POOLS"
  authorizer_id = aws_api_gateway_authorizer.cognito.id
}

resource "aws_api_gateway_integration" "list_bookings" {
  rest_api_id             = aws_api_gateway_rest_api.api.id
  resource_id             = aws_api_gateway_resource.bookings.id
  http_method             = aws_api_gateway_method.list_bookings.http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"
  uri                     = aws_lambda_function.fn["list_bookings"].invoke_arn
}

# GET /v1.0/bookings/{bookingId}
resource "aws_api_gateway_method" "get_booking" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = aws_api_gateway_resource.booking_id.id
  http_method   = "GET"
  authorization = "COGNITO_USER_POOLS"
  authorizer_id = aws_api_gateway_authorizer.cognito.id
}

resource "aws_api_gateway_integration" "get_booking" {
  rest_api_id             = aws_api_gateway_rest_api.api.id
  resource_id             = aws_api_gateway_resource.booking_id.id
  http_method             = aws_api_gateway_method.get_booking.http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"
  uri                     = aws_lambda_function.fn["get_booking"].invoke_arn
}

# PATCH /v1.0/bookings/{bookingId}/status (admin)
resource "aws_api_gateway_method" "update_booking_status" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = aws_api_gateway_resource.booking_status.id
  http_method   = "PATCH"
  authorization = "COGNITO_USER_POOLS"
  authorizer_id = aws_api_gateway_authorizer.cognito.id
}

resource "aws_api_gateway_integration" "update_booking_status" {
  rest_api_id             = aws_api_gateway_rest_api.api.id
  resource_id             = aws_api_gateway_resource.booking_status.id
  http_method             = aws_api_gateway_method.update_booking_status.http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"
  uri                     = aws_lambda_function.fn["update_booking_status"].invoke_arn
}

# POST /v1.0/bookings/{bookingId}/cancel
resource "aws_api_gateway_method" "cancel_booking" {
  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = aws_api_gateway_resource.booking_cancel.id
  http_method   = "POST"
  authorization = "COGNITO_USER_POOLS"
  authorizer_id = aws_api_gateway_authorizer.cognito.id
}

resource "aws_api_gateway_integration" "cancel_booking" {
  rest_api_id             = aws_api_gateway_rest_api.api.id
  resource_id             = aws_api_gateway_resource.booking_cancel.id
  http_method             = aws_api_gateway_method.cancel_booking.http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"
  uri                     = aws_lambda_function.fn["cancel_booking"].invoke_arn
}

# ══════════════════════════════════════════════════════════════════════
# CORS OPTIONS methods
# ══════════════════════════════════════════════════════════════════════

locals {
  cors_resources = {
    attractions = {
      resource_id = aws_api_gateway_resource.attractions.id
      methods     = "GET,OPTIONS"
    }
    attraction_id = {
      resource_id = aws_api_gateway_resource.attraction_id.id
      methods     = "GET,OPTIONS"
    }
    pricing_calculate = {
      resource_id = aws_api_gateway_resource.pricing_calculate.id
      methods     = "POST,OPTIONS"
    }
    pricing_config = {
      resource_id = aws_api_gateway_resource.pricing_config.id
      methods     = "GET,PUT,OPTIONS"
    }
    availability_check = {
      resource_id = aws_api_gateway_resource.availability_check.id
      methods     = "POST,OPTIONS"
    }
    bookings = {
      resource_id = aws_api_gateway_resource.bookings.id
      methods     = "GET,POST,OPTIONS"
    }
    booking_id = {
      resource_id = aws_api_gateway_resource.booking_id.id
      methods     = "GET,OPTIONS"
    }
    booking_status = {
      resource_id = aws_api_gateway_resource.booking_status.id
      methods     = "PATCH,OPTIONS"
    }
    booking_cancel = {
      resource_id = aws_api_gateway_resource.booking_cancel.id
      methods     = "POST,OPTIONS"
    }
  }
}

resource "aws_api_gateway_method" "cors_options" {
  for_each = local.cors_resources

  rest_api_id   = aws_api_gateway_rest_api.api.id
  resource_id   = each.value.resource_id
  http_method   = "OPTIONS"
  authorization = "NONE"
}

resource "aws_api_gateway_integration" "cors_options" {
  for_each = local.cors_resources

  rest_api_id = aws_api_gateway_rest_api.api.id
  resource_id = each.value.resource_id
  http_method = aws_api_gateway_method.cors_options[each.key].http_method
  type        = "MOCK"

  request_templates = {
    "application/json" = "{\"statusCode\": 200}"
  }
}

resource "aws_api_gateway_method_response" "cors_options_200" {
  for_each = local.cors_resources

  rest_api_id = aws_api_gateway_rest_api.api.id
  resource_id = each.value.resource_id
  http_method = aws_api_gateway_method.cors_options[each.key].http_method
  status_code = "200"

  response_parameters = {
    "method.response.header.Access-Control-Allow-Headers" = true
    "method.response.header.Access-Control-Allow-Methods" = true
    "method.response.header.Access-Control-Allow-Origin"  = true
  }

  response_models = {
    "application/json" = "Empty"
  }
}

resource "aws_api_gateway_integration_response" "cors_options_200" {
  for_each = local.cors_resources

  rest_api_id = aws_api_gateway_rest_api.api.id
  resource_id = each.value.resource_id
  http_method = aws_api_gateway_method.cors_options[each.key].http_method
  status_code = aws_api_gateway_method_response.cors_options_200[each.key].status_code

  response_parameters = {
    "method.response.header.Access-Control-Allow-Headers" = "'Content-Type,Authorization,X-Api-Key'"
    "method.response.header.Access-Control-Allow-Methods" = "'${each.value.methods}'"
    "method.response.header.Access-Control-Allow-Origin"  = "'*'"
  }
}

# ── Lambda invoke permissions ───────────────────────────────────────

resource "aws_lambda_permission" "apigw" {
  for_each = local.lambda_functions

  statement_id  = "AllowAPIGatewayInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.fn[each.key].function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_api_gateway_rest_api.api.execution_arn}/*"
}

# ── Deployment + Stage ──────────────────────────────────────────────

resource "aws_api_gateway_deployment" "api" {
  rest_api_id = aws_api_gateway_rest_api.api.id

  triggers = {
    redeployment = sha1(join(",", [
      sha1(file("${path.module}/api_gateway.tf")),
      sha1(file("${path.module}/lambda.tf")),
    ]))
  }

  depends_on = [
    aws_api_gateway_integration.list_attractions,
    aws_api_gateway_integration.get_attraction,
    aws_api_gateway_integration.calculate_price,
    aws_api_gateway_integration.get_pricing_config,
    aws_api_gateway_integration.update_pricing_config,
    aws_api_gateway_integration.check_availability,
    aws_api_gateway_integration.create_booking,
    aws_api_gateway_integration.list_bookings,
    aws_api_gateway_integration.get_booking,
    aws_api_gateway_integration.update_booking_status,
    aws_api_gateway_integration.cancel_booking,
    aws_api_gateway_integration.cors_options,
  ]

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_api_gateway_stage" "api" {
  deployment_id = aws_api_gateway_deployment.api.id
  rest_api_id   = aws_api_gateway_rest_api.api.id
  stage_name    = var.environment

  tags = {
    Name = "ndeya-cape-explore-api-${var.environment}"
  }
}
