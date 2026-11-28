from solmate_sdk import SolMateAPIClient
from local_creds import load_local_credentials
import datetime
import csv
import os
import logging

logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("solmate")

serial, password, _uri = load_local_credentials()

client = SolMateAPIClient(serial, logger=logger)
client.quickstart(password=password)

now = datetime.datetime.now()
start = now - datetime.timedelta(days=1)

result = client.request(
    "logs",
    {
        "timeframes": [
            {
                "start": start.isoformat()[:19],
                "end": now.isoformat()[:19],
                "resolution": 1,
            }
        ]
    },
)

entries = result.get("logs", [[]])[0]

if not entries:
    print("No log data returned.")
else:
    slot_duration = datetime.timedelta(minutes=15)
    rows = []
    for entry in entries:
        entry_start = datetime.datetime.fromisoformat(entry["start"])
        pv_power = entry.get("pv_power", [])
        battery_state = entry.get("battery_state", [])
        inject_power = entry.get("inject_power", [])
        for i in range(len(pv_power)):
            timestamp = entry_start + i * slot_duration
            rows.append(
                {
                    "timestamp": timestamp.strftime("%Y-%m-%d %H:%M"),
                    "pv_power_w": round(pv_power[i], 2) if i < len(pv_power) else "",
                    "battery_state_pct": round(battery_state[i] * 100, 1) if i < len(battery_state) else "",
                    "inject_power_w": round(inject_power[i], 2) if i < len(inject_power) else "",
                }
            )

    filename = f"solmate_logs_{now.strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp", "pv_power_w", "battery_state_pct", "inject_power_w"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"  {len(rows)} slots written to {os.path.abspath(filename)}")
