"""Laporan visual anomali pengadaan: Benford, frekuensi red flag, dan top paket berisiko."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from benford_law import benford_test
from red_flag_rules import apply_rules, rule_summary

ROOT = Path(__file__).resolve().parents[1]


def main(out_png=ROOT / "anomali_pengadaan.png", out_csv=ROOT / "paket_berisiko.csv"):
    df = apply_rules()
    bf = benford_test(df["nilai_kontrak_rp"].to_numpy())
    rs = rule_summary(df)
    top = df.sort_values(["skor_risiko", "nilai_kontrak_rp"], ascending=False)
    cols = ["paket_id", "instansi", "jenis_pengadaan", "metode", "pagu_rp", "nilai_kontrak_rp", "jumlah_penawar",
            "selisih_hari", "rasio_kontrak_pagu", "jumlah_red_flag", "skor_risiko", "tingkat_risiko", "nama_penyedia"]
    top[top["skor_risiko"] >= 3][cols].head(30).to_csv(out_csv, index=False)
    fig, axes = plt.subplots(1, 3, figsize=(17, 5))
    axes[0].bar(bf["digit"], np.array(bf["proporsi_observasi"]) * 100, color="#90caf9", label="observasi")
    axes[0].plot(bf["digit"], np.array(bf["proporsi_harapan"]) * 100, "o-", color="#c62828", label="Hukum Benford")
    axes[0].set_xlabel("Digit pertama"); axes[0].set_ylabel("%"); axes[0].set_title(f"Uji Benford (MAD={bf['mad']}, p={bf['p_value']})")
    axes[0].legend(fontsize=8); axes[0].grid(alpha=0.3, axis="y")
    axes[1].barh(rs["aturan"][::-1], rs["jumlah_paket"][::-1], color="#ef6c00")
    axes[1].set_title("Frekuensi Red Flag"); axes[1].set_xlabel("Jumlah paket"); axes[1].tick_params(axis="y", labelsize=7); axes[1].grid(alpha=0.3, axis="x")
    normal = df[df.skor_risiko < 3]; risky = df[df.skor_risiko >= 3]
    axes[2].scatter(normal["pagu_rp"] / 1e9, normal["rasio_kontrak_pagu"], s=12, alpha=0.45, color="#1565c0", label="risiko rendah/sedang")
    axes[2].scatter(risky["pagu_rp"] / 1e9, risky["rasio_kontrak_pagu"], s=28, alpha=0.9, color="#c62828", label="risiko tinggi")
    axes[2].axhline(0.95, color="black", ls="--", lw=1)
    axes[2].set_xlabel("Pagu (miliar Rp)"); axes[2].set_ylabel("Rasio kontrak / pagu"); axes[2].set_title("Sebaran Nilai Kontrak vs Pagu")
    axes[2].legend(fontsize=8); axes[2].grid(alpha=0.3)
    fig.suptitle("Deteksi Anomali Pengadaan Barang/Jasa Pemerintah")
    fig.tight_layout(); fig.savefig(out_png, dpi=120); plt.close(fig)
    return {"benford": bf, "rules": rs, "top": top.head(10), "png": str(out_png), "csv": str(out_csv)}


if __name__ == "__main__":
    r = main()
    print("Benford: MAD", r["benford"]["mad"], "| p-value", r["benford"]["p_value"], "| lolos:", r["benford"]["lolos_benford"])
    print(r["rules"].to_string(index=False))
    print("top paket berisiko:")
    print(r["top"][["paket_id", "instansi", "nilai_kontrak_rp", "skor_risiko", "tingkat_risiko", "nama_penyedia"]].to_string(index=False))
    print("grafik:", r["png"], "| csv:", r["csv"])
