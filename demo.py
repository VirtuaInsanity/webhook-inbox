import hmac
import json
import os
from urllib.request import Request, urlopen

body = json.dumps({"event_id": "evt-1", "order_id": "order-3", "amount_cents": 3900}).encode()
signature = hmac.digest(os.environ["WEBHOOK_KEY"].encode(), body, "sha256").hex()
request = Request("http://127.0.0.1:8000/events/", data=body,
                  headers={"Content-Type": "application/json", "X-Signature": signature})
for _ in range(2):
    with urlopen(request, timeout=3) as response:
        print(response.status, json.load(response))
