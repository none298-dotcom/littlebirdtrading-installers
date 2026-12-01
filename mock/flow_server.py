"""Loopback-only fixture for the checkout flow proof. Same synthetic data as server.py; /api/app/me answers a signed-in test account, Pro only while the state file exists."""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(__file__))
import server  # noqa: E402


def handler(markets, state_file):
    base = server.handler(markets)

    class Handler(base):
        def do_GET(self):
            if urlsplit(self.path).path == "/api/app/me":
                pro = os.path.exists(state_file)
                self.send({"signedIn": True, "email": "lee@example.com", "pro": pro, "markets": "all" if pro else [],
                           "guides": [], "checkedAt": server.iso(server.datetime.now(server.timezone.utc)), "offlineDays": 14}, 200)
                return
            super().do_GET()
    return Handler


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        markets = json.load(source)
    HTTPServer(("127.0.0.1", 8787), handler(markets, sys.argv[2])).serve_forever()
