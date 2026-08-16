#!/usr/bin/env python3
"""Regression tests for ElastiCache pricing CSV loading."""

import csv
import tempfile
import unittest

from pricing import PricingLoader


class PricingCsvLoaderTests(unittest.TestCase):
    def _loader_from_rows(self, rows):
        headers = [
            "Product Family",
            "Region Code",
            "Cache Engine",
            "TermType",
            "PricePerUnit",
            "Unit",
            "Operation",
            "Instance Type",
        ]
        temp = tempfile.NamedTemporaryFile("w", newline="", suffix=".csv", delete=False)
        with temp:
            writer = csv.DictWriter(temp, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)
        self.addCleanup(lambda: __import__("os").unlink(temp.name))
        return PricingLoader(temp.name)

    def test_csv_loader_normalizes_redis_oss_node_pricing(self):
        loader = self._loader_from_rows(
            [
                {
                    "Product Family": "Cache Instance",
                    "Region Code": "us-east-1",
                    "Cache Engine": "Redis OSS",
                    "TermType": "OnDemand",
                    "PricePerUnit": "0.123",
                    "Unit": "Hrs",
                    "Instance Type": "cache.r7g.large",
                }
            ]
        )

        self.assertEqual(
            loader.get_node_hourly_rate("us-east-1", "cache.r7g.large", "redis"),
            0.123,
        )

    def test_csv_loader_normalizes_redis_oss_serverless_pricing(self):
        loader = self._loader_from_rows(
            [
                {
                    "Product Family": "ElastiCache Serverless",
                    "Region Code": "us-east-1",
                    "Cache Engine": "Redis OSS",
                    "PricePerUnit": "0.0001",
                    "Unit": "GB-Hour",
                },
                {
                    "Product Family": "ElastiCache Serverless",
                    "Region Code": "us-east-1",
                    "Cache Engine": "Redis OSS",
                    "PricePerUnit": "0.000002",
                    "Unit": "ElastiCacheProcessingUnits",
                },
            ]
        )

        self.assertEqual(loader.get_serverless_storage_rate("us-east-1", "redis"), 0.0001)
        self.assertEqual(loader.get_serverless_ecpu_rate("us-east-1", "redis"), 0.000002)


if __name__ == "__main__":
    unittest.main()
