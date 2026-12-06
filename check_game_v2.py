
import json
import main

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")
g = [g for g in games if g["id"] == "g61486"][0]
feats = main.game_features(g)
print(f"visits: {g['visits']}")
print(f"favorites: {g['favorites']}")
print(f"avg_session_min: {g['avg_session_min']}")
print(f"days_since_release: {g['days_since_release']}")
print(json.dumps(feats, indent=2))
