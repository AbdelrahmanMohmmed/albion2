import requests

url = "https://raw.githubusercontent.com/broderickhyman/ao-bin-dumps/master/formatted/items.json"
save_path = "items.json"

try:
    response = requests.get(url)
    response.raise_for_status()  # Check for HTTP errors
    with open(save_path, "wb") as f:
        f.write(response.content)

    print(f"Downloaded successfully! Saved to {save_path}")

except Exception as e:
    print("Failed to download:", e)
