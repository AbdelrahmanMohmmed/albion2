import requests
from datetime import datetime, timedelta

def get_smart_market_data(item_id, city, window_hours=2):
    # API for historical price data
    url = f"https://www.albion-online-data.com/api/v2/stats/history/{item_id}.json?locations={city}&time-scale=1"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            return "API Error"

        data = response.json()
        if not data or not data[0]['data']:
            return "No data found for this item."

        # Loop to find data: Starts at 2h, goes up to 24h
        while window_hours <= 24:
            now = datetime.utcnow()
            limit_time = now - timedelta(hours=window_hours)
            
            # Filter prices within the current window and ignore Trolls (> 50,000 for a bag)
            recent_prices = [
                entry['avg_price'] for entry in data[0]['data']
                if datetime.strptime(entry['timestamp'], '%Y-%m-%dT%H:%M:%S') > limit_time
                and entry['avg_price'] < 50000 
            ]

            # If we found at least 5 data points, we can do the math
            if len(recent_prices) >= 5:
                break
            else:
                # Expand the search window by 2 hours and try again
                window_hours += 2

        if not recent_prices:
            return "No sales found even in the last 24 hours. Market is dead."

        # --- YOUR BUSINESS LOGIC ---
        recent_prices.sort()
        
        # Take the top 30 cheapest prices found in this window
        top_30 = recent_prices[:30]
        
        # Take the bottom half of those 30 (the competitive players)
        midpoint = len(top_30) // 2
        final_competitors = top_30[:max(1, midpoint)]
        
        business_mean = sum(final_competitors) / len(final_competitors)

        return {
            "Item": item_id,
            "City": city,
            "Search_Window": f"{window_hours} hours",
            "Business_Mean": round(business_mean, 2),
            "Prices_Found": len(recent_prices),
            "Cheapest_Recently": top_30[0]
        }

    except Exception as e:
        return f"Logic Error: {e}"

# Example Run
print(get_smart_market_data("T4_BAG", "Bridgewatch"))