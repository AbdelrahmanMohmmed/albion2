from seleniumbase import SB
import pandas as pd
from datetime import datetime
import time
import json

URL = "https://albiononlinetools.com/economy/gold.php"

start_date = datetime(2026, 1, 1).strftime("%m/%d/%Y")
end_date = datetime.now().strftime("%m/%d/%Y")

records = []

with SB(uc=True, headless=False) as sb:
    sb.open(URL)

    # Fill date form
    sb.clear('input[name="startDate"]')
    sb.type('input[name="startDate"]', start_date)

    sb.clear('input[name="endDate"]')
    sb.type('input[name="endDate"]', end_date)

    sb.click('button[name="submit"]')

    # Scroll to the chart
    sb.scroll_to("#chartContainerEurope")

    # Poll until CanvasJS chart for Europe is loaded
    data_points = []
    for i in range(20):  # try for ~20 seconds
        data_json = sb.execute_script("""
            if (window.CanvasJSCharts) {
                for (let i = 0; i < window.CanvasJSCharts.length; i++) {
                    let chart = window.CanvasJSCharts[i];
                    if (chart.container && chart.container.id === "chartContainerEurope") {
                        return JSON.stringify(chart.options.data[0].dataPoints);
                    }
                }
            }
            return null;
        """)
        if data_json and data_json != "null":
            data_points = json.loads(data_json)
            break
        time.sleep(1)

    if not data_points:
        print("❌ No data points found after waiting. Chart not loaded yet.")
    else:
        for point in data_points:
            ts = datetime.fromtimestamp(point["x"] / 1000)
            price = point["y"]
            records.append([ts.strftime("%Y-%m-%d %H:%M:%S"), price, "Europe"])

df = pd.DataFrame(records, columns=["datetime", "gold_price", "server"])
df.to_csv("albion_gold_europe_2026_present.csv", index=False)

print(f"✅ Saved {len(df)} records")
