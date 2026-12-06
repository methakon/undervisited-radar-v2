#!/usr/bin/env python3
"""Undervisited Radar forecaster.

Reads one snapshot of a simulated game platform and writes the ids of the games
under 25,000 visits it expects to pass 100,000 visits within the next 30 days,
likeliest first.

Two independent decisions, because they are worth different amounts:

  detect   Is this a week where anything broke out at all? An empty answer wins
           such a week outright and loses every other week, so it is worth more
           than ranking well. The platform's whole population is scanned: the
           share of games whose last week of daily visits beats their first week
           separates a no-breakout week (about 0.33-0.38) from a quiet week
           (0.43-0.50), a normal week (0.61-0.63) and a viral week (0.85-0.88)
           almost perfectly, and unlike any per-game feature it is the only
           signal that says how many breakouts to expect.

  rank     Among the eligible games, which reach 100,000? A regularised logistic
           model on shape features of the 14 daily counts plus favourites,
           session length and age. Fitted on the practice snapshots, coefficients
           below, so no data file is shipped.

The number of picks follows the detected week kind: naming far more games than
broke out costs points under the checker's formula, so a quiet week gets a short
list and a viral week the full ten.

Predictions came out of leave-one-snapshot-out validation over the twelve
practice cases; README.md holds the measured numbers.
"""

import json
import math
import os
import sys

# ---------------------------------------------------------------- model weights
# Logistic model on per-game features, standardised by the training moments.
RANK_FEATS = [
    "l_lvl", "rsl14", "rsl7", "sl5", "decay", "r3",
    "l_age", "fav", "sess", "accel", "l_s3",
]
RANK_MU = [
    4.624823, -0.002001, -0.015331, 0.201506, -0.378307, 0.448062,
    3.651685, 1.722481, 2.557692, 0.106169, 4.712229,
]
RANK_SD = [
    1.502240, 0.082035, 0.131089, 0.545763, 0.554347, 1.300301,
    1.480906, 0.472374, 0.557381, 1.003796, 1.546112,
]
RANK_W = [
    -6.659300, -1.750990, 0.574596, 0.840213, -0.719530, 1.405639,
    0.111611, -0.915210, 0.547447, 0.456064, 0.358820, 3.363459,
]

# Ridge model predicting the snapshot's number of breakouts from platform shape.
K_FEATS = [
    "f_up", "f_up_el", "med_sl", "med_sl_el", "mean_r",
    "mean_r_el", "p_r7", "p_sl", "est_up", "est_r",
]
K_MU = [
    0.577372, 0.633821, 0.007854, 0.019690, 0.624080,
    0.903515, 0.199648, 0.026140, 0.478799, 0.120566,
]
K_SD = [
    0.190415, 0.143624, 0.020649, 0.023149, 0.140769,
    0.147695, 0.160326, 0.021635, 0.280045, 0.135739,
]
K_W = [
    5.666667, 1.352764, 0.849788, 1.142151, -0.232043,
    0.648885, -0.569578, -0.051134, -0.350172, 1.765429, 0.886461,
]

# A predicted count below this is a no-breakout week: answer with an empty list.
EMPTY_BELOW = 0.5
# Picks for a predicted count of n breakouts: short lists are cheaper than wrong
# ones, so the map is deliberately conservative at the low end and caps at 10.
MAX_PICKS = 10


def picks_for(n_pred):
    """How many ids to name for a week predicted to have n_pred breakouts."""
    if n_pred < EMPTY_BELOW:
        return 0
    return max(1, min(MAX_PICKS, int(round(n_pred * 0.8))))


# ------------------------------------------------------------------ small maths
def slope(seq):
    """Least-squares slope of log1p(count) against day index."""
    n = len(seq)
    if n < 2:
        return 0.0
    ys = [math.log1p(max(0.0, x)) for x in seq]
    mx = (n - 1) / 2.0
    my = sum(ys) / n
    den = sum((x - mx) ** 2 for x in range(n))
    if not den:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(range(n), ys)) / den


def robust_slope(seq):
    """Median of successive log1p differences: shrugs off a one-day spike."""
    if len(seq) < 3:
        return 0.0
    diffs = sorted(
        math.log1p(max(0, seq[i + 1])) - math.log1p(max(0, seq[i]))
        for i in range(len(seq) - 1)
    )
    n = len(diffs)
    return diffs[n // 2] if n % 2 else (diffs[n // 2 - 1] + diffs[n // 2]) / 2.0


def median(xs):
    if not xs:
        return 0.0
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


# ------------------------------------------------------------------- features
def game_features(g):
    """Shape of one game's recent daily counts (any window length, 7 or 14)."""
    d = g["daily_visits"]
    v = max(1, g["visits"])
    w = len(d)
    half = w // 2
    rec = d[half:] or d
    lvl = sum(rec) / len(rec)
    peak = max(rec)
    n3 = min(3, w)
    prev3 = d[-2 * n3:-n3] or d[:n3]
    n5 = min(5, w)
    return {
        "l_lvl": math.log1p(lvl),
        "l_s3": math.log1p(sum(d[-n3:]) / len(d[-n3:])),
        "rsl14": robust_slope(d),
        "rsl7": robust_slope(rec),
        "sl5": slope(d[-n5:]),
        "r3": math.log((sum(d[-n3:]) / len(d[-n3:]) + 5) / (sum(prev3) / len(prev3) + 5)),
        "decay": math.log((d[-1] + 5) / (peak + 5)),
        "accel": slope(d[-n5:]) - slope(d[-2 * n5:-n5] or d[:n5]),
        "fav": math.log1p(g["favorites"] / v * 100.0),
        "sess": math.log1p(g["avg_session_min"]),
        "l_age": math.log1p(max(1, g["days_since_release"])),
    }


def share_rising(games):
    """Fraction of games whose recent half out-sums their earlier half."""
    if not games:
        return 0.5
    up = 0
    for g in games:
        d = g["daily_visits"]
        half = len(d) // 2
        if sum(d[half:]) > sum(d[:half]):
            up += 1
    return up / len(games)


def median_slope(games):
    return median([robust_slope(g["daily_visits"][len(g["daily_visits"]) // 2:]) for g in games])


def mean_weekly_ratio(games):
    if not games:
        return 0.0
    rs = []
    for g in games:
        d = g["daily_visits"]
        half = len(d) // 2
        recent = d[half:] or d
        early = d[:half] or d
        rs.append(math.log((sum(recent) / len(recent) + 3) / (sum(early) / len(early) + 3)))
    return sum(rs) / len(rs)


def platform_features(games):
    """How the whole platform is moving: the week's kind, and how many breakouts."""
    w = min(len(g["daily_visits"]) for g in games)
    totals = [sum(g["daily_visits"][i] for g in games) for i in range(w)]
    half = w // 2
    eligible = [g for g in games if g["visits"] < 25000]
    established = [g for g in games if g["visits"] >= 25000]
    r7 = math.log(max(1, sum(totals[half:])) / max(1, sum(totals[:half])))
    return {
        "f_up": share_rising(games),
        "f_up_el": share_rising(eligible or games),
        "med_sl": median_slope(games),
        "med_sl_el": median_slope(eligible or games),
        "mean_r": mean_weekly_ratio(games),
        "mean_r_el": mean_weekly_ratio(eligible or games),
        "p_r7": r7,
        "p_sl": slope(totals),
        "est_up": share_rising(established) if established else 0.5,
        "est_r": mean_weekly_ratio(established) if established else 0.0,
    }


def predict_breakout_count(games):
    """Expected number of breakouts this week; low means answer empty."""
    p = platform_features(games)
    z = K_W[0]  # intercept
    for k, m, s, w in zip(K_FEATS, K_MU, K_SD, K_W[1:]):
        z += w * ((p[k] - m) / s)
    return z


def rank_scores(eligible):
    """Logistic score per eligible game; higher means likelier to break out."""
    out = []
    for g in eligible:
        f = game_features(g)
        z = RANK_W[0]
        for k, m, s, w in zip(RANK_FEATS, RANK_MU, RANK_SD, RANK_W[1:]):
            z += w * ((f[k] - m) / s)
        out.append((z, g["id"]))
    return out


# --------------------------------------------------------------------- driver
def answer(snapshot):
    games = snapshot.get("games") or []
    eligible = [g for g in games if isinstance(g.get("visits"), (int, float)) and g["visits"] < 25000]
    if not games or not eligible:
        return []

    n_pred = predict_breakout_count(games)
    k = picks_for(n_pred)
    if k == 0:
        return []

    scored = rank_scores(eligible)
    scored.sort(key=lambda t: (-t[0], t[1]))
    return [gid for _, gid in scored[:k]]


def main(argv):
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    ids = argv[1:]
    if not ids:
        ids = sorted(f[:-3] for f in os.listdir(in_dir) if f.endswith(".in"))
    os.makedirs(out_dir, exist_ok=True)
    for case in ids:
        with open(os.path.join(in_dir, case + ".in"), "r", encoding="utf-8") as fh:
            snapshot = json.load(fh)
        ranked = answer(snapshot)
        with open(os.path.join(out_dir, case + ".out"), "w", encoding="utf-8") as fh:
            json.dump({"ranked": ranked}, fh)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
