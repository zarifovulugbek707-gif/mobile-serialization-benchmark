import base64
import csv
import json
import pickle
import time
import zlib


def generate_dataset(n_records: int) -> list[dict]:
    return [
        {
            "id": i,
            "user_id": 10000 + (i % 500),
            "status": "COMPLETED" if i % 3 != 0 else "PENDING",
            "amount": round(19.99 + (i % 100) * 1.35, 2),
            "tags": ["mobile", "api", f"tier_{i % 4}"],
        }
        for i in range(n_records)
    ]


def percentile(values: list[float], p: float) -> float:
    s = sorted(values)
    k = (len(s) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def bench_format(
    name: str, data: list[dict], encode_fn, decode_fn, runs: int = 30, warmup: int = 5
) -> dict:
    for _ in range(warmup):
        raw = encode_fn(data)
        _ = decode_fn(raw)

    enc_ms, dec_ms = [], []
    payload_bytes = 0
    for _ in range(runs):
        t0 = time.perf_counter()
        raw = encode_fn(data)
        t1 = time.perf_counter()
        _ = decode_fn(raw)
        t2 = time.perf_counter()

        payload_bytes = len(raw)
        enc_ms.append((t1 - t0) * 1000.0)
        dec_ms.append((t2 - t1) * 1000.0)

    return {
        "Format": name,
        "Records": len(data),
        "Payload_KB": round(payload_bytes / 1024.0, 2),
        "Ser_p50_ms": round(percentile(enc_ms, 50), 3),
        "Ser_p95_ms": round(percentile(enc_ms, 95), 3),
        "Deser_p50_ms": round(percentile(dec_ms, 50), 3),
        "Deser_p95_ms": round(percentile(dec_ms, 95), 3),
    }


def main() -> None:
    formats = [
        (
            "JSON (UTF-8)",
            lambda d: json.dumps(d).encode("utf-8"),
            lambda b: json.loads(b.decode("utf-8")),
        ),
        (
            "JSON + Base64",
            lambda d: base64.b64encode(json.dumps(d).encode("utf-8")),
            lambda b: json.loads(base64.b64decode(b).decode("utf-8")),
        ),
        (
            "JSON + Zlib",
            lambda d: zlib.compress(json.dumps(d).encode("utf-8"), level=6),
            lambda b: json.loads(zlib.decompress(b).decode("utf-8")),
        ),
        (
            "Pickle (Proto 5)",
            lambda d: pickle.dumps(d, protocol=5),
            lambda b: pickle.loads(b),
        ),
    ]

    results = []
    for n in [100, 1000, 10000]:
        dataset = generate_dataset(n)
        for fmt_name, enc, dec in formats:
            row = bench_format(fmt_name, dataset, enc, dec, runs=30, warmup=5)
            results.append(row)
            print(row)

    with open("mobile_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    print("\n=== ГОТОВАЯ MARKDOWN-ТАБЛИЦА ДЛЯ СТАТЬИ ===")
    headers = list(results[0].keys())
    print("| " + " | ".join(headers) + " |")
    print("|" + "|".join(["---"] * len(headers)) + "|")
    for r in results:
        print("| " + " | ".join(str(r[h]) for h in headers) + " |")


if __name__ == "__main__":
    main()
