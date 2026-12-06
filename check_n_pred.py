
import main
p = {
  "f_up": 0.4658753709198813,
  "f_up_el": 0.5495495495495496,
  "med_sl": -0.008498788184285289,
  "med_sl_el": 0.0,
  "mean_r": 0.45999664032228516,
  "mean_r_el": 0.6762099980592688,
  "p_r7": 0.11572717065011015,
  "p_sl": 0.018045534371512784,
  "est_up": 0.30434782608695654,
  "est_r": 0.042610854082194644
}

z = main.K_W[0]
for k, m, s, w in zip(main.K_FEATS, main.K_MU, main.K_SD, main.K_W[1:]):
    val = (p[k] - m) / s
    term = w * val
    print(f"{k:10}: {p[k]:8.4f} -> z={val:8.4f} * w={w:8.4f} = {term:8.4f}")
    z += term
print(f"Total n_pred: {z}")
