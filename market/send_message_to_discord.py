import discord
from constant import *

CHANNEL_ID = 1471627729446371388  # replace with your channel ID

intents = discord.Intents.default()
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"Logged in as {client.user}")

    channel = client.get_channel(CHANNEL_ID)
    if channel:
        await channel.send("/price name:bag server:Europe tier:4 enhancement:0 language:English")
    else:
        print("Channel not found")

    await client.close()  # bot exits after sending message

client.run(TOKEN)
