
import main
import math

g_61486 = {
  "l_lvl": 6.802236020566616,
  "l_s3": 6.90875477931522,
  "rsl14": 0.12506136696287395,
  "rsl7": 0.12339214389882391,
  "sl5": 0.04711837078136823,
  "r3": 0.148857911930741,
  "decay": -0.29203463645062294,
  "accel": -0.04595155442276218,
  "fav": 2.523512752296774,
  "sess": 3.563882963939251,
  "l_age": 2.70805020110221
}

z = main.RANK_W[0]
for k, m, s, w in zip(main.RANK_FEATS, main.RANK_MU, main.RANK_SD, main.RANK_W[1:]):
    val = (g_61486[k] - m) / s
    term = w * val
    print(f"{k:8}: w={w:8.4f} * ({g_61486[k]:8.4f} - {m:8.4f}) / {s:8.4f} = {term:8.4f}")
    z += term
print(f"Total z: {z}")
