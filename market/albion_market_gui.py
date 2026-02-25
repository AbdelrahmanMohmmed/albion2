import tkinter as tk
from tkinter import ttk, messagebox
from seleniumbase import SB
import pandas as pd

URL = "https://albiononlinetools.com/economy/price-search.php?server=europe"

ALLOWED_CITIES = ["Bridgewatch", "Caerleon", "Fort Sterling","Thetford","Martlock","Lymhurst"]
ALLOWED_GRADES = ["Normal", "Good", "Outstanding"]  # can add "Outstanding" etc.

TIER = "4"
ENCHANT = "0"
LANGUAGE = "1"

def fetch_prices(items):
    results = []

    with SB(uc=True, headless=True) as sb:
        sb.open(URL)
        sb.sleep(3)

        for item in items:
            sb.clear("#search")
            sb.type("#search", item)

            sb.select_option_by_value("#tier", TIER)
            sb.select_option_by_value("#enhancement", ENCHANT)
            sb.select_option_by_value("#language", LANGUAGE)

            sb.click("button[name='searchPrice']")
            sb.sleep(3)

            sb.click("div.item__item-thumb a")
            sb.sleep(2)

            sb.execute_script("scrollSell()")
            sb.sleep(2)

            sb.wait_for_element("#DataTables_Table_0 tbody tr", timeout=15)

            rows = sb.find_elements("#DataTables_Table_0 tbody tr")

            for row in rows:
                cols = row.find_elements("tag name", "td")

                city = cols[1].text.strip()
                price = int(cols[2].text.strip().replace(",", ""))

                results.append({
                    "item": item,
                    "city": city,
                    "price": price
                })

    return pd.DataFrame(results)


def analyze_prices(df):
    summary = []

    for item, group in df.groupby("item"):
        min_row = group.loc[group["price"].idxmin()]
        max_row = group.loc[group["price"].idxmax()]

        profit = max_row["price"] - min_row["price"]

        summary.append({
            "Item": item,
            "Buy City": min_row["city"],
            "Buy Price": min_row["price"],
            "Sell City": max_row["city"],
            "Sell Price": max_row["price"],
            "Profit": profit
        })

    return pd.DataFrame(summary)


def run_program():
    items_text = entry_items.get()

    if not items_text:
        messagebox.showerror("Error", "Enter item names separated by commas")
        return

    items = [i.strip() for i in items_text.split(",")]

    status_label.config(text="Fetching prices... please wait ⏳")
    root.update()

    df = fetch_prices(items)
    df = df[
    df["City"].apply(lambda x: any(city in x for city in ALLOWED_CITIES))
    & df["City"].apply(lambda x: any(grade in x for grade in ALLOWED_GRADES))
    ]

    summary_df = analyze_prices(df)

    show_table(summary_df)
    status_label.config(text="Done ✅")


def show_table(df):
    for row in tree.get_children():
        tree.delete(row)

    tree["columns"] = list(df.columns)
    tree["show"] = "headings"

    for col in df.columns:
        tree.heading(col, text=col)
        tree.column(col, width=120)

    for _, row in df.iterrows():
        tree.insert("", "end", values=list(row))


# ===== GUI =====
root = tk.Tk()
root.title("Albion Trading Assistant")
root.geometry("900x500")

label = tk.Label(root, text="Enter item names (comma separated):")
label.pack(pady=5)

entry_items = tk.Entry(root, width=80)
entry_items.pack(pady=5)
entry_items.insert(0, "bag, cape, torch")

btn = tk.Button(root, text="Fetch Prices", command=run_program)
btn.pack(pady=10)

status_label = tk.Label(root, text="")
status_label.pack()

tree = ttk.Treeview(root)
tree.pack(expand=True, fill="both", pady=10)

root.mainloop()
