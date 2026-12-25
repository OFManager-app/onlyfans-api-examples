"""What each account earned between two days, and the total.

Docs: https://www.ofmanager.com/api/docs/basic/account-earnings
"""
import os
import requests

res = requests.get(
    "https://api.ofmanager.com/v1/revenue/creators",
    params={"from": "2026-08-01", "to": "2026-08-31"},
    headers={"x-service-api-key": os.environ["OFM_API_KEY"]},
    timeout=30,
)
if not res.ok:
    raise SystemExit(f"{res.status_code} {res.text}")
report = res.json()
for account in report["accounts"]:
    print(account["username"], account["netCents"] / 100)
print("Total", report["total"]["netCents"] / 100)
