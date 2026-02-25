import requests

ITEM_URL = "https://raw.githubusercontent.com/broderickhyman/ao-bin-dumps/master/formatted/items.json"

def get_t4_t5_items():
    r = requests.get(ITEM_URL)
    data = r.json()

    items = []

    for item in data:
        item_id = item["UniqueName"]

        if item_id.startswith("T4_"):
            # skip test & unusable items
            if "NONTRADABLE" in item_id:
                continue
            items.append(item_id)

    return items

if __name__ == '__main__':
    ITEMS = get_t4_t5_items()

    print(f"Loaded {len(ITEMS)} items")
    print(ITEMS[:100])
