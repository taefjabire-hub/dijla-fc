import os, json, requests
from datetime import date

KEY = os.environ["FOOTBALL_API_KEY"]
H = {"X-Auth-Token": KEY}
BASE = "https://api.football-data.org/v4"

os.makedirs("data", exist_ok=True)

def save(name, obj):
    with open(f"data/{name}.json", "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False)

today = date.today().isoformat()
r = requests.get(f"{BASE}/matches?dateFrom={today}&dateTo={today}", headers=H)
save("matches", r.json())

for code in ["PL", "PD", "SA", "BL1", "FL1", "CL"]:
    r = requests.get(f"{BASE}/competitions/{code}/standings", headers=H)
    save(f"standings_{code}", r.json())
