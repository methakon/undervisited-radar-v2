
import json
import main

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")

def calc_score(g):
    f = main.game_features(g)
    z = main.RANK_W[0]
    results = {}
    for k, m, s, w in zip(main.RANK_FEATS, main.RANK_MU, main.RANK_SD, main.RANK_W[1:]):
        val = (f[k] - m) / s
        term = w * val
        results[k] = term
        z += term
    return z, results

for gid in ["g61486", "g45301", "g91975"]:
    g = [g for g in games if g["id"] == gid][0]
    z, res = calc_score(g)
    print(f"--- {gid} (Total: {z:.4f}) ---")
    for k, v in res.items():
        print(f"  {k:8}: {v:8.4f}")
