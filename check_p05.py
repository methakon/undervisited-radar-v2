
import json
import main

with open("examples/input/p05.in", "r") as f:
    data = json.load(f)
games = data.get("games")
eligible = [g for g in games if g["visits"] < 25000]
scored = main.rank_scores(eligible)
scored.sort(key=lambda t: (-t[0], t[1]))

with open("examples/reference/p05.out", "r") as f:
    ref = json.load(f)
ref_ranked = ref["ranked"]

print(f"Picks: {main.picks_for(main.predict_breakout_count(games))}")
print(f"Top 5 Predicted: {[gid for s, gid in scored[:5]]}")
print(f"Reference Ranked: {ref_ranked}")

for gid in ref_ranked + [gid for s, gid in scored[:3]]:
    g = [g for g in games if g["id"] == gid][0]
    z = main.rank_scores([g])[0][0]
    print(f"{gid}: {z:.4f}")
