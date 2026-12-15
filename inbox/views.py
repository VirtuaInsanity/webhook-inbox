import hmac

from django.conf import settings
from django.db import transaction
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Credit, Event


class Payment(serializers.Serializer):
    event_id = serializers.SlugField(max_length=64)
    order_id = serializers.SlugField(max_length=64)
    amount_cents = serializers.IntegerField(min_value=1, max_value=10**9)


@api_view(["POST"])
def accept(request):
    signature = hmac.digest(settings.WEBHOOK_KEY.encode(), request.body, "sha256").hex()
    supplied = request.headers.get("X-Signature", "")
    if not supplied.isascii() or not hmac.compare_digest(signature, supplied):
        return Response({"error": "invalid signature"}, status=403)
    payment = Payment(data=request.data)
    payment.is_valid(raise_exception=True)
    fields = dict(payment.validated_data)
    key = fields.pop("event_id")
    with transaction.atomic():
        event, created = Event.objects.get_or_create(event_id=key, defaults=fields)
        if created:
            Credit.objects.create(source=event, amount_cents=event.amount_cents)
        elif event.order_id != fields["order_id"] or event.amount_cents != fields["amount_cents"]:
            return Response({"error": "event id reused with different data"}, status=409)
    return Response({"event_id": key, "created": created}, status=201 if created else 200)
