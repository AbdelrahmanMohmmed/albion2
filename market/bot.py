import discord
from discord.ext import commands
import requests

TOKEN = "MTQ3MTYyODE2MDU5NTUyOTc4OA.GSY5bH.1hpSst3kPsmzQbOOKXNKiS6V4AHy8LsDt84yzw"

intents = discord.Intents.default()
intents.message_content = True  # REQUIRED

bot = commands.Bot(command_prefix="!", intents=intents)

CITIES = ["Caerleon", "Bridgewatch", "Lymhurst", "Martlock", "FortSterling", "Thetford"]

@bot.event
async def on_ready():
    print(f"Bot is online as {bot.user}")

@bot.command()
async def price(ctx, item: str):
    await ctx.send(f"🔍 Checking prices for **{item}** (Europe server)...")

    url = f"https://www.albion-online-data.com/api/v2/stats/prices/{item}"
    params = {
        "regions": "Europe",
        "qualities": 1
    }

    try:
        r = requests.get(url, params=params, timeout=10)
        data = r.json()
    except Exception as e:
        await ctx.send("❌ Error fetching data.")
        return

    if not data:
        await ctx.send("❌ No data found. Check item ID (example: T4_BAG)")
        return

    best_buy = None
    best_sell = None

    embed = discord.Embed(
        title=f"📦 Prices for {item} (EU)",
        color=0x00ff99
    )

    for p in data:
        city = p["city"]
        sell = p["sell_price_min"]
        buy = p["buy_price_max"]

        if sell > 0:
            if not best_sell or sell < best_sell["price"]:
                best_sell = {"city": city, "price": sell}

        if buy > 0:
            if not best_buy or buy > best_buy["price"]:
                best_buy = {"city": city, "price": buy}

        embed.add_field(
            name=city,
            value=f"Sell Min: {sell}\nBuy Max: {buy}",
            inline=True
        )

    if best_buy:
        embed.add_field(
            name="💰 Best Buy Order",
            value=f"{best_buy['city']} : {best_buy['price']}",
            inline=False
        )

    if best_sell:
        embed.add_field(
            name="🏆 Cheapest Sell Price",
            value=f"{best_sell['city']} : {best_sell['price']}",
            inline=False
        )

    embed.set_footer(text="Data from Albion Online Data Project (EU Server)")

    await ctx.send(embed=embed)

bot.run(TOKEN)
