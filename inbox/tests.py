import hmac
import json
from unittest.mock import patch

from django.conf import settings
from rest_framework.test import APITestCase

from .models import Credit, Event


class DeliveryTests(APITestCase):
    def send(self, cents=3900, valid=True):
        data = json.dumps(dict(event_id="evt-1", order_id="order-3", amount_cents=cents)).encode()
        sig = hmac.digest(settings.WEBHOOK_KEY.encode(), data, "sha256").hex()
        return self.client.post("/events/", data=data, content_type="application/json",
                                HTTP_X_SIGNATURE=sig if valid else "bad").status_code

    def test_repeated_delivery(self):
        self.assertEqual([self.send(), self.send()], [201, 200])
        self.assertEqual(Credit.objects.count(), 1)

    def test_conflict(self):
        self.send()
        self.assertEqual(self.send(5), 409)
        self.assertEqual(Credit.objects.get().amount_cents, 3900)

    def test_rejected_before_insert(self):
        self.assertEqual(self.send(valid=False), 403)
        self.assertEqual(self.send(-1), 400)
        self.assertFalse(Event.objects.exists())

    def test_retry_after_rollback(self):
        with patch.object(Credit.objects, "create", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                self.send()
        self.assertFalse(Event.objects.exists())
        self.assertEqual(self.send(), 201)
