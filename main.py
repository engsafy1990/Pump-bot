import os
import time
import requests
import asyncio
from telegram import Bot

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

bot = Bot(token=BOT_TOKEN)
seen = set()

def has_real_website(url):
    if not url:
        return False
    try:
        r = requests.get(url, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code != 200:
            return False
        text = r.text.lower()
        if len(text) < 2000:
            return False
        keywords = ["about", "token", "roadmap", "whitepaper", "community", "buy"]
        count = sum(1 for k in keywords if k in text)
        return count >= 2
    except:
        return False

async def check_new_coins():
    while True:
        try:
            url = "https://frontend-api.pump.fun/coins?offset=0&limit=50&sort=created_timestamp&order=DESC&includeNsfw=false"
            res = requests.get(url, timeout=10).json()
            for coin in res:
                mint = coin.get("mint")
                if mint in seen:
                    continue
                seen.add(mint)
                mcap = coin.get("usd_market_cap", 0)
                if not (1000 <= mcap <= 5000):
                    continue
                website = coin.get("website")
                twitter = coin.get("twitter")
                name = coin.get("name")
                symbol = coin.get("symbol")
                if not website or not twitter:
                    continue
                if not has_real_website(website):
                    continue
                msg = f"🔥 عملة جديدة\n\nالاسم: {name} (${symbol})\nماركت كاب: ${int(mcap)}\nالموقع: {website}\nX: {twitter}\nالعنوان: `{mint}`\nDexScreener: https://dexscreener.com/solana/{mint}"
                await bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode="Markdown")
        except Exception as e:
            print(f"Error: {e}")
        await asyncio.sleep(10)

if __name__ == "__main__":
    asyncio.run(check_new_coins())
