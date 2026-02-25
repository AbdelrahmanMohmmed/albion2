import requests
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime
import os

# ================= CONFIG ===================

BASE_URL = "https://albiononlinetools.com/economy/item.php"

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://albiononlinetools.com/"
}

ALLOWED_CITIES = ["Thetford","Fort Sterling", "Lymhurst","Caerleon"]
ALLOWED_QUALITIES = ["Normal", "Good", "Outstanding"]

DATA_FOLDER = "Data"

ITEMS = [
    ("PLANKS", 4),
    ("ore", 4),
    ("PLANKS", 5),
    ("ore", 5),
]

# ============================================


def ensure_data_folder():
    if not os.path.exists(DATA_FOLDER):
        os.makedirs(DATA_FOLDER)
        print(f"Created folder: {DATA_FOLDER}")


def get_item_prices(item_name, tier):
    item_code = f"T{tier}_{item_name.upper()}"
    url = f"{BASE_URL}?itemPrice={item_code}&server=europe"

    print(f"Fetching {item_code} ...")

    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")
    table = soup.find("table", class_="tableDataC")

    if not table:
        print(f"No table found for {item_code}")
        return pd.DataFrame()

    rows = table.tbody.find_all("tr")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data = []

    for row in rows:
        cols = row.find_all("td")

        city = cols[1].get_text(strip=True)
        price_text = cols[2].get_text(strip=True).replace(",", "")
        last_update = cols[3].get_text(strip=True)

        if not price_text.isdigit():
            continue

        price = int(price_text)

        if not any(c in city for c in ALLOWED_CITIES):
            continue

        if not any(q in city for q in ALLOWED_QUALITIES):
            continue

        data.append([
            item_code,
            item_name,
            tier,
            city,
            price,
            last_update,
            timestamp
        ])

    df = pd.DataFrame(data, columns=[
        "ItemCode",
        "ItemName",
        "Tier",
        "CityQuality",
        "Price",
        "LastUpdate",
        "CollectedTime"
    ])

    return df


def analyze_profit_per_item(df):
    results = []

    for item in df["ItemCode"].unique():
        item_df = df[df["ItemCode"] == item]

        buy = item_df.loc[item_df["Price"].idxmin()]
        sell = item_df.loc[item_df["Price"].idxmax()]

        profit = sell["Price"] - buy["Price"]
        percent = (profit / buy["Price"]) * 100

        results.append({
            "Item": item,
            "BuyCity": buy["CityQuality"],
            "BuyPrice": buy["Price"],
            "SellCity": sell["CityQuality"],
            "SellPrice": sell["Price"],
            "Profit": profit,
            "ProfitPercent": round(percent, 2)
        })

    return pd.DataFrame(results)


def save_item_csv(df, item_name, tier):
    timestamp_file = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"{timestamp_file}_T{tier}_{item_name.upper()}.csv"
    filepath = os.path.join(DATA_FOLDER, filename)

    df.to_csv(filepath, index=False)
    print(f"Saved: {filepath}")


def main():
    ensure_data_folder()

    for item_name, tier in ITEMS:
        df = get_item_prices(item_name, tier)

        if df.empty:
            print(f"No data for {item_name}")
            continue

        print("\nCollected Data:")
        print(df)

        save_item_csv(df, item_name, tier)

        profit_df = analyze_profit_per_item(df)

        print("\nBEST TRADE FOR", f"T{tier}_{item_name.upper()}")
        print(profit_df)
        print("-" * 50)


if __name__ == "__main__":
    main()
