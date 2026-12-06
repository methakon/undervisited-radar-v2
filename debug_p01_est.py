
import json
import main

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
games = data.get("games")
established = [g for g in games if g["visits"] >= 25000]
print(f"Est count: {len(established)}")
rising = 0
for g in established:
    d = g["daily_visits"]
    half = len(d) // 2
    if sum(d[half:]) > sum(d[:half]):
        rising += 1
        # print(f"  {g['id']}: {sum(d[:half])} -> {sum(d[half:])}")
print(f"Rising count: {rising}")
print(f"Ratio: {rising / len(established)}")
