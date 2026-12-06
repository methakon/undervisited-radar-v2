
import json

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")
g_91975 = [g for g in games if g["id"] == "g91975"][0]
print(f"g91975 daily_visits: {g_91975['daily_visits']}")
g_45301 = [g for g in games if g["id"] == "g45301"][0]
print(f"g45301 daily_visits: {g_45301['daily_visits']}")
