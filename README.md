# mobile-serialization-benchmark
Empirical benchmark of JSON, Base64, Zlib, and Pickle serialization on mobile devices
# Mobile Data Serialization and Compression Benchmark

Reproducible benchmark comparing **JSON (UTF-8)**, **JSON + Base64**, **JSON + Zlib** (level 6), and **Pickle (Protocol 5)** across **100**, **1,000**, and **10,000** structured records in a mobile terminal environment.

## Author & Affiliation
- **Author:** Ulug'bek Nurbekovich Zarifov
- **Affiliation:** Qarshi State Technical University
- **Contact:** zarifovulugbek707@gmail.com

## Environment
- **Runtime:** Termux / Python 3 (`[укажите версию Python, например: Python 3.12.x]`)
- **Device:** `[укажите модель смартфона и версию Android]`
- **Dependencies:** Python standard library only (`json`, `pickle`, `zlib`, `base64`, `csv`, `time`)

## How to Run
```bash
python mobile_benchmark.py

