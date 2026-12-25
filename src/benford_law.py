"""Uji Hukum Benford atas nilai kontrak pengadaan (digit pertama)."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import chi2 as chi2_dist

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {d: np.log10(1 + 1 / d) for d in range(1, 10)}


def first_digit(values):
    v = np.abs(np.asarray(values, dtype=float))
    v = v[v > 0]
    return np.array([int(str(float(x)).lstrip("0.").replace(".", "")[0]) if False else int(f"{x:.6e}"[0]) for x in v])


def benford_test(values, threshold_mad=0.015):
    vals = np.abs(np.asarray(values, dtype=float)); vals = vals[vals >= 1]
    digs = np.array([int(str(int(round(x)))[0]) if x >= 1 else 1 for x in vals])
    n = len(digs)
    obs = np.array([(digs == d).sum() for d in range(1, 10)], dtype=float)
    exp = np.array([EXPECTED[d] * n for d in range(1, 10)])
    obs_p = obs / n; exp_p = np.array([EXPECTED[d] for d in range(1, 10)])
    mad = float(np.mean(np.abs(obs_p - exp_p)))
    chi2 = float(np.sum((obs - exp) ** 2 / exp))
    p_value = float(chi2_dist.sf(chi2, df=8))
    return {"n": int(n), "digit": list(range(1, 10)), "observasi": obs.astype(int).tolist(), "harapan": exp.round(1).tolist(),
            "proporsi_observasi": obs_p.round(4).tolist(), "proporsi_harapan": exp_p.round(4).tolist(),
            "mad": round(mad, 4), "chi2": round(chi2, 3), "p_value": round(p_value, 5),
            "lolos_benford": bool(mad <= threshold_mad and p_value > 0.05)}


if __name__ == "__main__":
    df = pd.read_csv(ROOT / "data/lpse_sample.csv")
    r = benford_test(df["nilai_kontrak_rp"].to_numpy())
    print("n:", r["n"], "| MAD:", r["mad"], "| chi2:", r["chi2"], "| p-value:", r["p_value"], "| lolos Benford:", r["lolos_benford"])
    res = pd.DataFrame({"digit": r["digit"], "observasi_pct": (np.array(r["proporsi_observasi"]) * 100).round(1), "benford_pct": (np.array(r["proporsi_harapan"]) * 100).round(1)})
    print(res.to_string(index=False))
