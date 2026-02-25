import requests
import pandas as pd
from bs4 import BeautifulSoup
import tkinter as tk
from tkinter import ttk, messagebox

BASE_URL = "https://albiononlinetools.com/economy/item.php"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://albiononlinetools.com/"
}

ALLOWED_QUALITIES = ["Normal", "Good", "Outstanding", "Excellent", "Masterpiece"]
ALL_CITIES = ["Bridgewatch", "Caerleon", "Fort Sterling", "Lymhurst", "Martlock", "Thetford", "Brecilien"]


def get_item_prices(item_name, tier):
    item_code = f"T{tier}_{item_name.upper()}"
    url = f"{BASE_URL}?itemPrice={item_code}&server=europe"

    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")

    # IMPORTANT: correct table selector
    table = soup.find("table", class_="tableDataC")

    if not table:
        print("Table not found!")
        return pd.DataFrame()

    rows = table.find("tbody").find_all("tr")

    data = []

    for row in rows:
        cols = row.find_all("td")
        city = cols[1].get_text(strip=True)
        price = int(cols[2].get_text(strip=True).replace(",", ""))
        last_update = cols[3].get_text(strip=True)

        data.append([item_code, city, price, last_update])

    df = pd.DataFrame(data, columns=["Item", "City", "Price", "LastUpdate"])
    return df

def filter_df(df, selected_cities, selected_qualities):
    return df[
        df["City"].apply(lambda x: any(c in x for c in selected_cities)) &
        df["City"].apply(lambda x: any(q in x for q in selected_qualities))
    ]


def analyze_profit(df):
    buy = df.loc[df["Price"].idxmin()]
    sell = df.loc[df["Price"].idxmax()]

    profit = sell["Price"] - buy["Price"]
    percent = (profit / buy["Price"]) * 100

    return buy, sell, profit, percent


def run_analysis():
    items = item_entry.get().split(",")
    tier = tier_entry.get()

    if not items or not tier:
        messagebox.showerror("Error", "Enter items and tier")
        return

    selected_cities = [city for city, var in city_vars.items() if var.get()]
    selected_qualities = [q for q, var in quality_vars.items() if var.get()]

    if not selected_cities or not selected_qualities:
        messagebox.showerror("Error", "Select at least one city and one quality")
        return

    all_data = pd.DataFrame()

    for item in items:
        item = item.strip().lower()
        try:
            df = get_item_prices(item, tier)
            all_data = pd.concat([all_data, df])
        except Exception as e:
            print("Error fetching", item, e)

    if all_data.empty:
        messagebox.showerror("Error", "No data found")
        return

    filtered = filter_df(all_data, selected_cities, selected_qualities)

    if filtered.empty:
        messagebox.showinfo("Result", "No data after filtering")
        return

    buy, sell, profit, percent = analyze_profit(filtered)

    text.delete("1.0", tk.END)
    text.insert(tk.END, filtered.to_string(index=False))
    text.insert(tk.END, "\n\nBEST BUY:\n")
    text.insert(tk.END, str(buy))
    text.insert(tk.END, "\n\nBEST SELL:\n")
    text.insert(tk.END, str(sell))
    text.insert(tk.END, f"\n\nPROFIT: {profit} silver ({percent:.2f}%)")


# ---------------- GUI ---------------- #
if __name__ == '__main__':
    root = tk.Tk()
    root.title("Albion Trading Tool")
    root.geometry("1000x700")

    frame = tk.Frame(root)
    frame.pack(pady=10)

    tk.Label(frame, text="Items (comma separated):").grid(row=0, column=0)
    item_entry = tk.Entry(frame, width=40)
    item_entry.insert(0, "bag, cape")
    item_entry.grid(row=0, column=1)

    tk.Label(frame, text="Tier:").grid(row=1, column=0)
    tier_entry = tk.Entry(frame, width=10)
    tier_entry.insert(0, "5")
    tier_entry.grid(row=1, column=1, sticky="w")

    # Cities
    city_frame = tk.LabelFrame(root, text="Cities")
    city_frame.pack(pady=5)

    city_vars = {}
    for city in ALL_CITIES:
        var = tk.BooleanVar(value=True)
        cb = tk.Checkbutton(city_frame, text=city, variable=var)
        cb.pack(side="left")
        city_vars[city] = var

    # Qualities
    quality_frame = tk.LabelFrame(root, text="Qualities")
    quality_frame.pack(pady=5)

    quality_vars = {}
    for q in ALLOWED_QUALITIES:
        var = tk.BooleanVar(value=True)
        cb = tk.Checkbutton(quality_frame, text=q, variable=var)
        cb.pack(side="left")
        quality_vars[q] = var

    run_btn = tk.Button(root, text="Run Analysis", command=run_analysis, bg="green", fg="white")
    run_btn.pack(pady=10)

    text = tk.Text(root, wrap="none", height=25)
    text.pack(fill="both", expand=True)

    root.mainloop()
