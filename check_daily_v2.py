
import json

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")
g_91975 = [g for g in games if g["id"] == "g91975"][0]
print(f"g91975 visits: {g_91975['visits']}")
print(f"g91975 daily_visits: {g_91975['daily_visits']}")
print(f"sum daily: {sum(g_91975['daily_visits'])}")
