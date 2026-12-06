
import json
import main

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")
eligible = [g for g in games if g["visits"] < 25000]
scored = main.rank_scores(eligible)
scored.sort(key=lambda t: (-t[0], t[1]))
for s, gid in scored[:10]:
    print(f"{gid}: {s}")
