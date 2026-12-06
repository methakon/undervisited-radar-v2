
import json

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")
for gid in ["g30555", "g91975", "g45301"]:
    g = [g for g in games if g["id"] == gid][0]
    print(f"{gid}: {g['daily_visits']}")
