"""A pay sheet: what each chatter sold and their commission, as a CSV.

Docs: https://www.ofmanager.com/api/docs/basic/employee-reports
"""
import csv
import os
import sys
import requests

FROM, TO = "2026-12-14", "2026-12-20"
RATE = 0.05  # 5%

res = requests.get(
    "https://api.ofmanager.com/v1/employees/reports",
    params={"from": FROM, "to": TO},
    headers={"x-service-api-key": os.environ["OFM_API_KEY"]},
    timeout=30,
)
if not res.ok:
    raise SystemExit(f"{res.status_code} {res.text}")

sheet = csv.writer(sys.stdout)
sheet.writerow(["Name", "PPVs sold", "Tips", "Commission"])
for person in res.json()["employees"]:
    # after OnlyFans' cut; use grossCents if you pay on the full price
    ppvs, tips = person["sales"]["netCents"], person["tips"]["netCents"]
    sheet.writerow([person["name"], ppvs / 100, tips / 100, round((ppvs + tips) * RATE) / 100])
