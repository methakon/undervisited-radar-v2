# Undervisited Radar forecaster

Entry for make.fun's *Undervisited Radar: Rank the Next Roblox Breakout*.

Each snapshot is one simulated week of a game platform. For every `/input/<id>.in`
the program writes `/output/<id>.out` holding `{"ranked": [game ids]}`: at most ten
ids, each a game under 25,000 visits, the ones expected to reach 100,000 visits
within the 30 days after the snapshot, likeliest first.

```sh
python3 main.py p01              # one case, via MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR
python3 evaluate.py              # every practice case, scored by the real checker
python3 evaluate.py p07 p08      # a subset
```

`main.py` is Python 3.13, standard library only, no network, deterministic, and
runs a 340-game snapshot in about 45 ms. Nothing but `main.py` is needed at
grading time — the model coefficients are constants in the file.

## The two decisions

**detect.** An empty list scores 1 on a week where nothing broke out and 0 on every
other week, so it is worth more than ranking well. The signal is the platform
population, not any single game: the share of all games whose recent half of daily
visits out-sums their earlier half. Measured on the twelve practice snapshots:

    nothing broke out   0.326  0.374  0.380
    quiet  (2-4)        0.433  0.466  0.496
    normal (4-8)        0.613  0.619  0.630
    viral  (11-18)      0.853  0.860  0.877

The same statistic over established games only (`visits >= 25,000`) separates the
empty weeks even more cleanly (0.155-0.183 versus 0.243 and up). A ridge model on
ten platform summaries turns this into an expected breakout count; below 0.5 the
program answers empty. In leave-one-snapshot-out validation that threshold
classified all twelve weeks correctly — 3/3 empty weeks answered empty, and no
week with breakouts answered empty. It is the most valuable part of this entry
and also the most robust: the platform features are large-population averages, so
they do not depend on any one game's noise.

**rank.** Which eligible games reach 100,000. The target is a threshold on a
quantity whose scale varies by two orders of magnitude between games, so I model
the *log* of the next 30 days' daily level. Two decompositions were tried and
both lost to the direct one below in out-of-sample score, so the shipped model
predicts the 100,000 outcome directly with a regularised logistic model on
per-game shape features:

- trailing log level of daily visits,
- robust (median-difference) slope over all 14 days and over the last 7,
- least-squares slope over the last 5 days, acceleration,
- a peak-versus-last decay term,
- three-day ratio, three-day level,
- log age, favourites per visit, log session length.

The robust median-difference slope replaced a plain least-squares slope and was
worth about one pass on its own (8/12 to 9/12): it is not dragged upward by a
single spike day, which the rules warn some games have. Light ridge-style L2 on
the standardised features; the score is flat across penalty 0.3-3 and across a
wide pick-count scale, so the result is not a knife-edge fit.

## Measured numbers

Scored by make.fun's own checker (`node examples/reference/checker/pack/main.ts`),
never by a re-implementation.

**Leave-one-snapshot-out** — model refit on eleven snapshots, scored on the
twelfth. This is the number that generalises and the one to trust:

    LOO        9/12 pass at the 0.4 bar, mean score 0.6077
               empty weeks 3/3 correct, no week with breakouts answered empty
               top-10 hit rate 33/68 breakout games (chance would be ~5)

Per case (leave-one-out):

    case  truth  pred    K   score
    p01       2  2.68    2   0.000
    p02       2  4.41    4   0.390
    p03       3  1.51    1   0.469
    p04       5  7.35    6   0.571
    p05       4  7.37    6   0.303
    p06       7  7.86    6   0.598
    p07      15 11.60    9   0.460
    p08      14 15.07   10   0.836
    p09      16 12.97   10   0.665
    p10       0  0.22    0   1.000
    p11       0 -0.98    0   1.000
    p12       0 -2.36    0   1.000

**In-sample** (the shipped coefficients were fit on all twelve; this is what
`evaluate.py` prints, including the sponsor's own `ex1` case):

    11/13 passed, mean score 0.6508

The gap between 11/13 in-sample and 9/12 out-of-sample is the honest cost of
fitting on twelve snapshots. Both numbers are reported because neither alone is
the whole story.

## What did not work, and what it means

- **Predicting the growth factor and the required level separately.** This is the
  structurally correct decomposition — `log(outcome) ≈ log(30 · level) + growth` —
  and it validated at 0.10 mean score against 0.55 for the direct model. Reason:
  the "required growth" term is itself predictable from the snapshot
  (small, recent games need the most growth and reliably get some), so it cancels
  against the signal instead of adding to it.
- **Predicting `log(outcome)` with plain ridge.** It ranks almost entirely by
  current size, which is right about magnitude and wrong about which game crosses
  the line: 0.07 mean score.
- **Bigger feature sets and interaction terms.** Adding platform features as
  per-game interactions, curvature, trough depth and peak share moved the score by
  at most one case and usually down. The eleven-feature set ships because it is
  the smallest of the good ones.
- **Getting the list length exactly right.** The per-case table shows this is now
  the dominant error, not the ordering. p01 has 2 breakouts, is predicted to have
  2.68, and still scores 0 — both true breakouts rank outside the top two. p05 has
  4, is predicted to have 7.4, and the extra picks push the score to 0.30. With 2-4
  breakouts among ~200 eligible games, the top few slots are close to a lottery.

An oracle that ranks by the *realised* growth of the next 30 days and takes the
top 10 still only reaches 39 of the 68 breakout games — the remaining ones are
flat at the snapshot and start rising afterwards, which the rules say nothing in
the snapshot shows. That is the ceiling, and this entry is a few passes below it.

## Files

    main.py        the entry: features, detector, ranking, output
    evaluate.py    harness: runs main.py per case and scores with the real checker
    README.md      this file
    LICENSE        MIT

The `_explore*.py`, `_fit.py` files used during development are not part of the
deliverable and have been removed from the committed tree; their findings are the
tables above.

## License

MIT. See `LICENSE`.
