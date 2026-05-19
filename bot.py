import os
import time
import requests
import logging
import json
import asyncio
from dotenv import load_dotenv
from telegram import Bot
from telegram.constants import ParseMode

# Load environment variables
load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", 30)) # seconds
PROCESSED_IDS_FILE = "processed_ids.txt"

# API Endpoints
BANKR_LAUNCHES_API = "https://api.bankr.bot/token-launches"
DEXSCREENER_API = "https://api.dexscreener.com/latest/dex/tokens/"

# Logging setup
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def load_processed_ids():
    if os.path.exists(PROCESSED_IDS_FILE):
        with open(PROCESSED_IDS_FILE, "r") as f:
            return set(f.read().splitlines())
    return set()

def save_processed_ids(ids):
    with open(PROCESSED_IDS_FILE, "w") as f:
        for _id in ids:
            f.write(f"{_id}\n")

def get_dexscreener_data(token_address):
    try:
        response = requests.get(f"{DEXSCREENER_API}{token_address}")
        if response.status_code == 200:
            data = response.json()
            if data.get("pairs"):
                # Get the first pair (usually the most relevant)
                return data["pairs"][0]
    except Exception as e:
        logger.error(f"Error fetching DexScreener data: {e}")
    return None

def format_message(launch, dex_data):
    token_name = launch.get("tokenName", "Unknown")
    token_symbol = launch.get("tokenSymbol", "Unknown")
    token_address = launch.get("tokenAddress", "N/A")
    deployer = launch.get("deployer", {}).get("walletAddress", "Unknown")
    fee_recipient = launch.get("feeRecipient", {}).get("walletAddress", "Unknown")
    
    price = "N/A"
    liquidity = "N/A"
    socials_text = ""
    
    if dex_data:
        price = f"${dex_data.get('priceUsd', 'N/A')}"
        liq_data = dex_data.get('liquidity', {})
        liquidity = f"${liq_data.get('usd', 'N/A'):,.2f}" if isinstance(liq_data.get('usd'), (int, float)) else "N/A"
        
        # Socials
        info = dex_data.get("info", {})
        socials = info.get("socials", [])
        websites = info.get("websites", [])
        
        social_links = []
        for s in socials:
            social_links.append(f"[{s.get('type').capitalize()}]({s.get('url')})")
        for w in websites:
            social_links.append(f"[Website]({w.get('url')})")
        
        if social_links:
            socials_text = "\n🌐 *Sosial Media:* " + " | ".join(social_links)

    msg = (
        f"🚀 *Token Baru di Bankr.bot!*\n\n"
        f"💎 *Nama:* {token_name} ({token_symbol})\n"
        f"💰 *Harga:* {price}\n"
        f"💧 *Liquidity:* {liquidity}\n"
        f"📝 *CA:* `{token_address}`\n"
        f"{socials_text}\n"
        f"👤 *Deployer:* `{deployer}`\n"
        f"💸 *Fee Recipient:* `{fee_recipient}`\n\n"
        f"🔍 [DexScreener](https://dexscreener.com/base/{token_address}) | "
        f"🐦 [Search on X](https://x.com/search?q={token_address})\n"
    )
    return msg

async def main():
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logger.error("TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not found in .env")
        return

    bot = Bot(token=TELEGRAM_BOT_TOKEN)
    processed_launches = load_processed_ids()

    logger.info("Bot started monitoring...")

    while True:
        try:
            response = requests.get(BANKR_LAUNCHES_API)
            if response.status_code == 200:
                data = response.json()
                launches = data.get("launches", [])
                
                # Sort by timestamp to process oldest first if multiple new ones
                launches.sort(key=lambda x: x.get("timestamp", 0))

                new_launches_found = False
                for launch in launches:
                    activity_id = launch.get("activityId")
                    if activity_id and activity_id not in processed_launches:
                        token_address = launch.get("tokenAddress")
                        logger.info(f"New token detected: {token_address}")
                        
                        # Wait a bit for DexScreener to index
                        await asyncio.sleep(5) 
                        dex_data = get_dexscreener_data(token_address)
                        
                        message = format_message(launch, dex_data)
                        await bot.send_message(
                            chat_id=TELEGRAM_CHAT_ID,
                            text=message,
                            parse_mode=ParseMode.MARKDOWN,
                            disable_web_page_preview=False
                        )
                        
                        processed_launches.add(activity_id)
                        new_launches_found = True
                
                if new_launches_found:
                    save_processed_ids(processed_launches)
            
            else:
                logger.error(f"Failed to fetch launches: {response.status_code}")

        except Exception as e:
            logger.error(f"Error in main loop: {e}")

        await asyncio.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    asyncio.run(main())
