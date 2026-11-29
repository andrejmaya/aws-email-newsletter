import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

newsletter_directory = Path(__file__).resolve().parents[1] / "src" / "newsletter_email"
sys.path.insert(0, str(newsletter_directory))

current_directory = Path.cwd()
os.chdir(newsletter_directory)
try:
    import newsletter
finally:
    os.chdir(current_directory)


class NewsletterLocalModeTests(unittest.TestCase):
    @patch.dict(os.environ, {"LOCAL_TEST": "true"}, clear=True)
    def test_main_does_not_create_aws_clients_in_local_mode(self):
        with (
            patch.object(
                newsletter.boto3,
                "client",
                side_effect=AssertionError("AWS client created"),
            ) as client,
            patch.object(newsletter, "rssfeed_xml"),
            patch.object(newsletter, "rssfeed_json"),
            patch.object(newsletter, "render_mail", return_value=""),
        ):
            newsletter.main({}, None)

        client.assert_not_called()


if __name__ == "__main__":
    unittest.main()
