# deteksi-anomali-pengadaan

Deteksi anomali pengadaan barang/jasa pemerintah: uji Hukum Benford atas nilai kontrak, aturan red flag (kontrak hampir pagu, penawar tunggal, penunjukan langsung besar, penyedia berulang), skor risiko, dan laporan grafik.

## Struktur Proyek

```
deteksi-anomali-pengadaan/
├── .gitignore
├── requirements.txt
├── data/
│   ├── lpse_sample.csv
├── src/
│   ├── benford_law.py
│   ├── red_flag_rules.py
│   ├── report_viz.py
```

## Cara Menjalankan

```bash
pip install -r requirements.txt
python src/benford_law.py
python src/red_flag_rules.py
python src/report_viz.py
```

Grafik di `anomali_pengadaan.png`; 30 paket berisiko tertinggi di `paket_berisiko.csv`.

## Catatan Data

Data di folder `data/` adalah data sintetis/contoh yang dihasilkan dengan seed tetap
agar proyek dapat dijalankan langsung. Ganti dengan data asli (BMKG, BPS, OpenStreetMap,
dsb.) dengan skema kolom yang sama.

## Lisensi

MIT
