terraform {
  required_version = ">= 1.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.0"
    }
    null = {
      source  = "hashicorp/null"
      version = "~> 3.0"
    }
  }

  backend "s3" {}
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "Ndeya-Cape-Explore"
      Environment = var.environment
      ManagedBy   = "Terraform"
      AccountId   = var.aws_account_id
    }
  }
}

# ── Account validation ───────────────────────────────────────────────
data "aws_caller_identity" "current" {}

resource "null_resource" "account_validation" {
  lifecycle {
    precondition {
      condition     = data.aws_caller_identity.current.account_id == var.aws_account_id
      error_message = "DEPLOYMENT BLOCKED: Wrong AWS account! Expected ${var.aws_account_id}, got ${data.aws_caller_identity.current.account_id}."
    }
  }
}
