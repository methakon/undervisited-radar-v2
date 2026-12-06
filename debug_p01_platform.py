
import json
import main

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")
p = main.platform_features(games)
print(json.dumps(p, indent=2))
