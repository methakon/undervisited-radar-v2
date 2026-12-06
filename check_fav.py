
import json

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")
g = [g for g in games if g["id"] == "g30555"][0]
print(f"g30555: visits={g['visits']} fav={g['favorites']} ratio={g['favorites']/max(1, g['visits']):.4f} age={g['days_since_release']}")
