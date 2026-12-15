from django.db import models


class Event(models.Model):
    event_id = models.CharField(max_length=64, primary_key=True)
    order_id = models.CharField(max_length=64)
    amount_cents = models.PositiveIntegerField()
    received_at = models.DateTimeField(auto_now_add=True)


class Credit(models.Model):
    source = models.OneToOneField(Event, on_delete=models.PROTECT)
    amount_cents = models.PositiveIntegerField()
