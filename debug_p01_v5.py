
import json
import main

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")
eligible = [g for g in games if g["visits"] < 25000]

def calc_score(g):
    f = main.game_features(g)
    z = main.RANK_W[0]
    for k, m, s, w in zip(main.RANK_FEATS, main.RANK_MU, main.RANK_SD, main.RANK_W[1:]):
        val = (f[k] - m) / s
        term = w * val
        z += term
    return z

scored = []
for g in eligible:
    scored.append((calc_score(g), g["id"], g["visits"], g["favorites"]))
scored.sort(key=lambda t: (-t[0], t[1]))

for s, gid, v, f in scored[:30]:
    print(f"{gid}: {s:.4f} visits={v} fav={f}")
