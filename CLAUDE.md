# CLAUDE.md - Ndeya Cape Explore

## Project Purpose

Ndeya Cape Explore — Cape Town private tour booking platform. Customers browse attractions, build custom itineraries, get dynamic pricing, and book private vehicle tours.

## Architecture

- **Frontend**: React + Vite + TypeScript + Tailwind CSS (SPA on S3 + CloudFront)
- **Backend**: Python 3.12 Lambda functions (ARM64) behind API Gateway (REST, REGIONAL)
- **Database**: DynamoDB single-table design (`ndeya-cape-explore-{env}`)
- **Auth**: Cognito User Pool with admin group
- **Events**: EventBridge custom bus → Lambda (email) + SQS (notifications)
- **IaC**: Terraform, S3 backend

## Directory Structure

```
3_ndeya_cape_explore/
  src/handlers/       # Lambda handlers (13 functions)
  src/models/         # Pydantic models
  src/dao/            # DynamoDB data access objects
  src/services/       # Business logic
  src/exceptions/     # Custom exception hierarchy
  src/utils/          # Shared utilities
  tests/unit/         # Unit tests (pytest + moto)
  tests/integration/  # Integration tests
  scripts/            # Seed data scripts
  docs/seed-data/     # JSON seed data files
  terraform/          # Infrastructure as code
  frontend/           # React SPA
```

## Environments

| Environment | Account ID   | Region    | Profile |
|-------------|-------------|-----------|---------|
| DEV         | 536580886816 | eu-west-1 | dev     |

## Commands

```bash
# Tests
pytest tests/unit/ -v
pytest tests/unit/test_pricing_service.py -v

# Lint
ruff check src/ tests/
ruff format src/ tests/

# Terraform
cd terraform
terraform init -backend-config=environments/backend-dev.hcl
terraform plan -var-file=environments/dev.tfvars
terraform apply -var-file=environments/dev.tfvars

# Frontend
cd frontend
npm install
npm run dev          # Local dev server
npm run build        # Production build
```

## DynamoDB Single-Table Design

Table: `ndeya-cape-explore-{env}` | PAY_PER_REQUEST | PITR enabled

| Entity        | PK                  | SK                      |
|---------------|---------------------|-------------------------|
| Booking       | BOOKING#{id}        | METADATA                |
| Attraction    | ATTRACTION#{id}     | METADATA                |
| PricingConfig | CONFIG#PRICING      | CURRENT                 |
| Availability  | AVAIL#{YYYY-MM-DD}  | SLOT#{vehicleType}      |

GSIs: GSI1 (status/region), GSI2 (date/category), GSI3 (customer/all)

## API Routes

All routes prefixed with `/v1.0/`. Public: attractions, pricing/calculate, availability/check.
Protected (Cognito): bookings CRUD, pricing config.

## Conventions

- Handlers use AWS Lambda Powertools (Logger, Tracer, Metrics)
- Pydantic v2 for request/response validation
- Response builder for consistent HTTP responses with CORS
- Fire-and-forget EventBridge publishing (no saga)
- Haversine distance for route calculation
- Prices in ZAR (South African Rand), rounded to nearest R5
