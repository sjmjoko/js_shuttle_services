#!/usr/bin/env python3
"""Seed pricing configuration into DynamoDB from the JSON seed-data file."""

from __future__ import annotations

import argparse
import json
import os
import sys


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed pricing config into DynamoDB")
    parser.add_argument(
        "--table-name",
        default="ndeya-cape-explore-dev",
        help="DynamoDB table name (default: ndeya-cape-explore-dev)",
    )
    parser.add_argument(
        "--region",
        default="eu-west-1",
        help="AWS region (default: eu-west-1)",
    )
    args = parser.parse_args()

    # Set env vars BEFORE importing DAOs (they read env at module level)
    os.environ["AWS_REGION"] = args.region
    os.environ["DYNAMODB_TABLE"] = args.table_name

    # Add project src/ to sys.path so DAO imports resolve
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src_path = os.path.join(project_root, "src")
    if src_path not in sys.path:
        sys.path.insert(0, src_path)

    from dao.pricing_dao import PricingDao
    from models.pricing import PricingConfig

    # Load seed data
    seed_file = os.path.join(project_root, "docs", "seed-data", "pricing-config.json")
    with open(seed_file, "r") as f:
        pricing_data = json.load(f)

    dao = PricingDao(table_name=args.table_name)

    config = PricingConfig(**pricing_data)
    dao.put_config(config)

    print(f"Pricing config loaded into {args.table_name} ({args.region}).")


if __name__ == "__main__":
    main()
