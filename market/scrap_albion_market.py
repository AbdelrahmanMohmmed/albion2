from seleniumbase import SB
import pandas as pd

URL = "https://albiononlinetools.com/economy/price-search.php?server=europe"

def get_item_prices(item_name):
    rows_data = []

    with SB(uc=True, headless=True) as sb:
        sb.open(URL)
        sb.sleep(3)

        sb.type("#search", item_name)
        sb.select_option_by_value("#tier", "4")
        sb.select_option_by_value("#enhancement", "0")
        sb.select_option_by_value("#language", "1")
        sb.click("button[name='searchPrice']")
        sb.sleep(3)

        sb.click("div.item__item-thumb a")
        sb.sleep(3)
        sb.execute_script("scrollSell()")
        sb.sleep(2)

        sb.wait_for_element("#DataTables_Table_0 tbody tr", timeout=15)
        rows = sb.find_elements("#DataTables_Table_0 tbody tr")

        for row in rows:
            cols = row.find_elements("tag name", "td")

            city = cols[1].text.strip()
            price = int(cols[2].text.strip().replace(",", ""))

            rows_data.append({
                "item": item_name,
                "city": city,
                "price": price
            })

    return pd.DataFrame(rows_data)

items = ["bag", "cape", "torch"]

all_df = pd.DataFrame()

for item in items:
    print(f"Fetching {item} ...")
    df = get_item_prices(item)
    all_df = pd.concat([all_df, df], ignore_index=True)

print("\nAll data:")
print(all_df)

best_sell = all_df.loc[all_df.groupby("item")["price"].idxmax()]

print("\nBest city to sell each item:")
print(best_sell)

best_sell = best_sell.sort_values(by="price", ascending=False)
