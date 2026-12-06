
import json
import main

for case in ["p01", "p05"]:
    with open(f"examples/input/{case}.in", "r") as f:
        data = json.load(f)
    games = data.get("games")
    eligible = [g for g in games if g["visits"] < 25000]
    scored = main.rank_scores(eligible)
    scored.sort(key=lambda t: (-t[0], t[1]))
    
    with open(f"examples/reference/{case}.out", "r") as f:
        ref = json.load(f)
    ref_ranked = ref["ranked"]
    
    print(f"--- {case} ---")
    print(f"Picks: {main.picks_for(main.predict_breakout_count(games))}")
    print(f"Ref Ranked: {ref_ranked}")
    
    for gid in ref_ranked:
        g = [g for g in games if g["id"] == gid][0]
        z = main.rank_scores([g])[0][0]
        print(f"Ref {gid} Score: {z:.4f}")
        
    for s, gid in scored[:5]:
        print(f"Pred {gid} Score: {s:.4f}")
