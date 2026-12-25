"""What each chatter sold and sent between two days. Uses sync.py next to it.

Docs: https://www.ofmanager.com/api/docs/integrate
"""
from sync import ofm

report = ofm("/v1/employees/reports", **{"from": "2026-12-14", "to": "2026-12-20"})
for person in report["employees"]:
    sold = (person["sales"]["netCents"] + person["tips"]["netCents"]) / 100
    print(f"{person['name']:<20} ${sold:>10,.2f}  {person['messagesSent']} messages, {person['unlockRate']}% unlocked")
