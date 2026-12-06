
import json
import main

with open("examples/input/p01.in", "r") as f:
    data = json.load(f)
print(f"P01 Predictions: {main.answer(data)}")
