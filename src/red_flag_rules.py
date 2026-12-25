"""Aturan red flag anomali pengadaan dan skor risiko paket."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RULES = {
    "kontrak_hampir_pagu": ("Nilai kontrak >= 95% pagu", 2),
    "penawar_tunggal": ("Hanya 1 penawar", 2),
    "penunjukan_langsung_besar": ("Penunjukan langsung > Rp200 juta", 2),
    "selisih_hari_singkat": ("Jarak pengumuman ke kontrak <= 3 hari", 1),
    "penyedia_berulang": ("Penyedia menang >= 4 paket di instansi yang sama", 2),
    "nilai_bulat_jutaan": ("Nilai kontrak bulat jutaan penuh", 1),
}


def load_paket(path=ROOT / "data/lpse_sample.csv"):
    df = pd.read_csv(path)
    df["tanggal_pengumuman"] = pd.to_datetime(df["tanggal_pengumuman"])
    df["tanggal_kontrak"] = pd.to_datetime(df["tanggal_kontrak"])
    df["selisih_hari"] = (df["tanggal_kontrak"] - df["tanggal_pengumuman"]).dt.days
    df["rasio_kontrak_pagu"] = (df["nilai_kontrak_rp"] / df["pagu_rp"]).round(4)
    return df


def apply_rules(df=None):
    df = load_paket() if df is None else df.copy()
    win_count = df.groupby(["instansi", "nama_penyedia"])["paket_id"].transform("count")
    flags = pd.DataFrame(index=df.index)
    flags["kontrak_hampir_pagu"] = (df["rasio_kontrak_pagu"] >= 0.95).astype(int)
    flags["penawar_tunggal"] = (df["jumlah_penawar"] == 1).astype(int)
    flags["penunjukan_langsung_besar"] = ((df["metode"] == "penunjukan_langsung") & (df["nilai_kontrak_rp"] > 200_000_000)).astype(int)
    flags["selisih_hari_singkat"] = (df["selisih_hari"] <= 3).astype(int)
    flags["penyedia_berulang"] = (win_count >= 4).astype(int)
    flags["nilai_bulat_jutaan"] = (df["nilai_kontrak_rp"] % 1_000_000 == 0).astype(int)
    out = pd.concat([df, flags], axis=1)
    out["jumlah_red_flag"] = flags.sum(axis=1)
    out["skor_risiko"] = sum(flags[c] * w for c, (_, w) in RULES.items())
    out["indikasi_anomali_pred"] = (out["skor_risiko"] >= 3).astype(int)
    out["tingkat_risiko"] = pd.cut(out["skor_risiko"], bins=[-1, 1, 3, 100], labels=["Rendah", "Sedang", "Tinggi"]).astype(str)
    return out


def rule_summary(df=None):
    df = apply_rules(df) if df is None and False else (apply_rules() if df is None else df)
    rows = [{"aturan": RULES[c][0], "kode": c, "bobot": RULES[c][1], "jumlah_paket": int(df[c].sum()),
             "persen": round(float(df[c].mean() * 100), 2)} for c in RULES]
    return pd.DataFrame(rows).sort_values("jumlah_paket", ascending=False).reset_index(drop=True)


if __name__ == "__main__":
    df = apply_rules()
    print("paket berisiko tinggi:", int((df["tingkat_risiko"] == "Tinggi").sum()), "dari", len(df))
    print(rule_summary(df).to_string(index=False))
    from sklearn.metrics import precision_score, recall_score, f1_score
    if "indikasi_anomali" in df:
        print("evaluasi vs label:", {"precision": round(precision_score(df.indikasi_anomali, df.indikasi_anomali_pred), 3),
                                      "recall": round(recall_score(df.indikasi_anomali, df.indikasi_anomali_pred), 3),
                                      "f1": round(f1_score(df.indikasi_anomali, df.indikasi_anomali_pred), 3)})
