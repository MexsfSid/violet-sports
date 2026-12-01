
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://www.thesportsdb.com/api/v1/json/123/"

def fetch(endpoint):
    request = urllib.request.Request(
        API + endpoint,
        headers={"User-Agent": "VioletSports/1.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)

data = fetch("eventsnextleague.php?id=4328")
events = []

for match in data.get("events") or []:
    home = match.get("strHomeTeam")
    away = match.get("strAwayTeam")
    timestamp = match.get("strTimestamp")

    if not home or not away or not timestamp:
        continue

    try:
        start = datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        )
        if start.tzinfo is None:
            start = start.replace(tzinfo=timezone.utc)
    except ValueError:
        continue

    events.append({
        "competition": match.get("strLeague") or "Premier League",
        "participants": [home, away],
        "startsAt": start.isoformat(),
        "status": "upcoming",
        "featured": True,
        "homeBadge": match.get("strHomeTeamBadge"),
        "awayBadge": match.get("strAwayTeamBadge")
    })

if not events:
    raise RuntimeError("La API no devolvio eventos validos")

events.sort(key=lambda event: event["startsAt"])

Path("violet-sports.json").write_text(
    json.dumps({"events": events}, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print(f"Violet Sports: {len(events)} eventos actualizados")
