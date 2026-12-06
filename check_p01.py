
import json
import main

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")
n_pred = main.predict_breakout_count(games)
print(f"n_pred: {n_pred}")
print(f"picks: {main.picks_for(n_pred)}")
