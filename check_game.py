
import json
import main

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")
g = [g for g in games if g["id"] == "g61486"][0]
feats = main.game_features(g)
print(json.dumps(feats, indent=2))
