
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
        # print(f"  {k}: {f[k]:.4f} | z: {val:.4f} | score: {term:.4f}")
        z += term
    return z

for gid in ["g61486", "g45301", "g91975"]:
    g = [g for g in games if g["id"] == gid][0]
    print(f"{gid}: {calc_score(g)}")
