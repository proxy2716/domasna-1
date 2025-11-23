import csv
import os
from datetime import date, datetime, timedelta
from typing import List, Dict, Optional

CSV_PATH = "prices.csv"


# =========================
#  Помошни функции за CSV
# =========================

def read_existing_rows() -> List[Dict[str, str]]:
    if not os.path.exists(CSV_PATH):
        return []

    rows: List[Dict[str, str]] = []
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    return rows


def append_rows_to_csv(rows: List[Dict[str, str]]) -> None:
    if not rows:
        return

    file_exists = os.path.exists(CSV_PATH)
    fieldnames = [
        "symbol",
        "date",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "market_cap",
    ]

    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        for r in rows:
            writer.writerow(r)


# =========================
#  Fake API client (пример)
# =========================

class FakeApiClient:

    def list_active_symbols(self, limit: int = 20) -> List[str]:
        all_symbols = ["BTC", "ETH", "XRP", "SOL", "DOGE", "BNB", "ADA", "LTC"]
        return all_symbols[:limit]

    def get_ohlcv(
        self, symbol: str, start_date: date, end_date: date
    ) -> List[Dict[str, str]]:
        rows: List[Dict[str, str]] = []
        current = start_date
        while current <= end_date:
            rows.append(
                {
                    "symbol": symbol,
                    "date": current.strftime("%Y-%m-%d"),
                    "open": "1.0",
                    "high": "2.0",
                    "low": "0.5",
                    "close": "1.5",
                    "volume": "12345",
                    "market_cap": "1000000",
                }
            )
            current += timedelta(days=1)
        return rows


# =========================
#  Филтер 1 – листа симболи
# =========================

def filter_1_get_active_symbols(api_client: FakeApiClient, limit: int = 20) -> List[str]:
    symbols = api_client.list_active_symbols(limit=limit)
    return symbols


# ===================================
#  Филтер 2 – последен зачуван датум
# ===================================

def filter_2_check_last_dates(symbols: List[str]) -> List[Dict[str, Optional[str]]]:
    rows = read_existing_rows()
    last_dates: Dict[str, Optional[str]] = {s: None for s in symbols}

    for r in rows:
        s = r.get("symbol")
        d = r.get("date")
        if s not in last_dates:
            continue
        if d is None:
            continue
        if last_dates[s] is None or d > last_dates[s]:
            last_dates[s] = d

    result: List[Dict[str, Optional[str]]] = []
    for s in symbols:
        result.append({"symbol": s, "last_date": last_dates[s]})
    return result


# ===================================
#  Филтер 3 – преземање и складирање
# ===================================

def compute_start_date(last_date_str: Optional[str], years_back: int = 10) -> date:
    today = date.today()
    if last_date_str is None:
        try:
            start = date(today.year - years_back, today.month, today.day)
        except ValueError:
            start = date(today.year - years_back, 1, 1)
        return start
    else:
        d = datetime.strptime(last_date_str, "%Y-%m-%d").date()
        return d + timedelta(days=1)


def filter_3_fetch_and_store(
    missing_info_list: List[Dict[str, Optional[str]]],
    api_client: FakeApiClient,
) -> int:
    total_inserted = 0

    for item in missing_info_list:
        symbol = item["symbol"]
        last_date_str = item["last_date"]
        start_date = compute_start_date(last_date_str)
        end_date = date.today()

        if start_date > end_date:
            continue

        new_rows = api_client.get_ohlcv(symbol, start_date, end_date)
        append_rows_to_csv(new_rows)
        total_inserted += len(new_rows)

    return total_inserted


# =========================
#  Main pipeline и тајмер
# =========================

def main_pipeline(limit_symbols: int = 20) -> None:
    api_client = FakeApiClient()

    symbols = filter_1_get_active_symbols(api_client, limit=limit_symbols)
    print(f"[F1] Active symbols ({len(symbols)}):", symbols)

    info = filter_2_check_last_dates(symbols)
    print("[F2] Last dates info (пример за првите неколку):", info[:5])

    inserted = filter_3_fetch_and_store(info, api_client)
    print(f"[F3] Inserted {inserted} new rows into {CSV_PATH}")


if __name__ == "__main__":
    import time

    start = time.perf_counter()
    main_pipeline(limit_symbols=5)
    end = time.perf_counter()
    print(f"Total time: {end - start:.2f} seconds")
print("hello")