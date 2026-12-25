"""A small server that takes the sale webhook, checks its signature and prints the sale.

Docs: https://www.ofmanager.com/api/docs/basic/webhook
"""
import hashlib
import hmac
import json
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer


def verify(raw_body: bytes, header: str, secret: str) -> bool:
    parts = dict(part.split("=", 1) for part in header.split(",") if "=" in part)
    signed = parts.get("t", "").encode() + b"." + raw_body
    expected = hmac.new(secret.encode(), signed, hashlib.sha256).hexdigest()
    fresh = abs(time.time() - float(parts.get("t") or 0)) < 300
    return fresh and hmac.compare_digest(expected, parts.get("v1", ""))


class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        ok = verify(body, self.headers.get("x-ofm-signature", ""), os.environ["OFM_WEBHOOK_SECRET"])
        self.send_response(200 if ok else 401)
        self.end_headers()
        if ok and self.headers["x-ofm-event"] == "transaction.observed":
            sale = json.loads(body)["data"]
            print(sale["accountId"], sale["kind"], sale["status"], sale["netCents"] / 100)


if __name__ == "__main__":
    HTTPServer(("", 8080), Receiver).serve_forever()
