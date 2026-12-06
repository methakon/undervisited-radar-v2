
import json
import main

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")
eligible = [g for g in games if g["visits"] < 25000]

scored = []
for g in eligible:
    f = main.game_features(g)
    z = main.RANK_W[0]
    for k, m, s, w in zip(main.RANK_FEATS, main.RANK_MU, main.RANK_SD, main.RANK_W[1:]):
        z += w * ((f[k] - m) / s)
    scored.append((z, g["id"]))
scored.sort(key=lambda t: (-t[0], t[1]))

for s, gid in scored[:10]:
    g = [g for g in games if g["id"] == gid][0]
    spike = main.game_features(g)["recent_spike"]
    print(f"{gid}: score={s:.4f} spike={spike:.4f} visits={g['visits']}")
