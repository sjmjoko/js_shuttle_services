variable "aws_account_id" {
  description = "Target AWS account ID"
  type        = string
}

variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "eu-west-1"
}

variable "environment" {
  description = "Environment name (dev, sit, prod)"
  type        = string
}

variable "log_retention_days" {
  description = "CloudWatch log retention in days"
  type        = number
  default     = 30
}

variable "lambda_log_level" {
  description = "Log level for Lambda functions"
  type        = string
  default     = "INFO"
}

variable "ses_sender_email" {
  description = "Verified SES email address for sending notifications"
  type        = string
  default     = "bookings@ndeya.co.za"
}

variable "whatsapp_phone_number_id" {
  description = "Meta WhatsApp Cloud API phone number ID"
  type        = string
  default     = ""
}

variable "whatsapp_access_token" {
  description = "Meta WhatsApp Cloud API access token"
  type        = string
  default     = ""
  sensitive   = true
}

variable "admin_whatsapp_number" {
  description = "Admin WhatsApp number for booking alerts (E.164 format, e.g. 27821234567)"
  type        = string
  default     = ""
}
