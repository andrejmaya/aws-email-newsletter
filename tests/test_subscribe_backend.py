import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-1")
os.environ.setdefault("AWS_EC2_METADATA_DISABLED", "true")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "subscribe_backend"))

import app as subscribe_backend


class SubscribeBackendTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(
            os.environ,
            {
                "EMAIL_WHITELIST_PATTERN": r"@example\.com$",
                "SNS_SUBSCRIBERS_ARN": "arn:aws:sns:us-east-1:123456789012:subscribers",
            },
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)

    @patch.object(subscribe_backend.sns_client, "subscribe")
    def test_subscribes_email_matching_whitelist(self, subscribe):
        response = subscribe_backend.lambda_handler(
            {"body": '{"email":"reader@example.com"}'}, None
        )

        self.assertEqual(response["statusCode"], 200)
        subscribe.assert_called_once_with(
            TopicArn="arn:aws:sns:us-east-1:123456789012:subscribers",
            Protocol="email",
            Endpoint="reader@example.com",
        )

    @patch.object(subscribe_backend.sns_client, "subscribe")
    def test_does_not_subscribe_email_outside_whitelist(self, subscribe):
        response = subscribe_backend.lambda_handler({"body": '{"email":"reader@other.com"}'}, None)

        self.assertNotEqual(response["statusCode"], 200)
        subscribe.assert_not_called()


if __name__ == "__main__":
    unittest.main()
