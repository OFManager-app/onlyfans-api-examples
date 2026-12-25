"""Clicks, new fans and earnings of every tracking link and free trial link.

Docs: https://www.ofmanager.com/api/docs/basic/links
"""
import os
import requests

res = requests.get(
    "https://api.ofmanager.com/v1/growth/links",
    headers={"x-service-api-key": os.environ["OFM_API_KEY"]},
    timeout=30,
)
if not res.ok:
    raise SystemExit(f"{res.status_code} {res.text}")
for link in res.json()["links"]:
    print(link["name"], link["clicks"], link["joined"], link["netCents"] / 100)
