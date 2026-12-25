"""Lists your OnlyFans accounts with their ids. The id is what every other call uses.

Docs: https://www.ofmanager.com/api/docs/basic/creator-accounts
"""
import os
import requests

res = requests.get(
    "https://api.ofmanager.com/v1/accounts",
    headers={"x-service-api-key": os.environ["OFM_API_KEY"]},
    timeout=30,
)
if not res.ok:
    raise SystemExit(f"{res.status_code} {res.text}")
for account in res.json()["accounts"]:
    print(account["accountId"], account.get("username"), account["status"])
