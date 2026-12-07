import unittest
from webhook_dispatcher import WebhookDispatcher


class TestWebhookDispatcher(unittest.TestCase):
    def test_dlq_on_failure(self):
        wd = WebhookDispatcher("sec", max_retries=2)
        ok = wd.dispatch("https://hook.test", {"event": "paid"}, lambda u, p, s: False)
        self.assertFalse(ok)
        self.assertEqual(len(wd.dlq), 1)


if __name__ == "__main__":
    unittest.main()
