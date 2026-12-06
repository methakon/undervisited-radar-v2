
import json
import main
import os

cases = sorted(f[:-3] for f in os.listdir("examples/input") if f.endswith(".in"))
for case in cases:
    if case == "ex1": continue
    with open(f"examples/input/{case}.in", "r") as f:
        data = json.load(f)
    games = data.get("games")
    eligible = [g for g in games if g["visits"] < 25000]
    scored = main.rank_scores(eligible)
    scored.sort(key=lambda t: (-t[0], t[1]))
    
    with open(f"examples/reference/{case}.out", "r") as f:
        ref = json.load(f)
    ref_ranked = set(ref["ranked"])
    
    n_pred = main.predict_breakout_count(games)
    k = main.picks_for(n_pred)
    pred_ranked = set([gid for s, gid in scored[:k]])
    
    tp = len(pred_ranked & ref_ranked)
    print(f"{case}: k={k} ref={len(ref_ranked)} TP={tp}")
