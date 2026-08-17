import json, csv, time
from concurrent.futures import ThreadPoolExecutor
import urllib.request

def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.loads(r.read().decode())

info = get("https://api.binance.com/fapi/v1/exchangeInfo")
symbols = [s["symbol"] for s in info["symbols"] if s["quoteAsset"] == "USDT" and s["contractType"] == "PERPETUAL"]
print("永续合约:", len(symbols))

def fetch(sym):
    try:
        d = get(f"https://api.binance.com/fapi/v1/fundingRate?symbol={sym}&limit=1000")
        return [(sym, x["fundingTime"]//1000, float(x["fundingRate"])) for x in d]
    except Exception:
        return []

rows = []
with ThreadPoolExecutor(max_workers=20) as ex:
    for i, res in enumerate(ex.map(fetch, symbols)):
        rows.extend(res)
        if (i+1) % 50 == 0:
            print(f"进度 {i+1}/{len(symbols)}")

with open("funding_data.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["symbol", "time_utc", "rate"])
    for r in rows:
        w.writerow(r)
print("完成:", len(rows), "条")
