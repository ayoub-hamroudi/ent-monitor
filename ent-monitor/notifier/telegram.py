import httpx
from utils.logger import get_logger

logger = get_logger(__name__)

class TelegramNotifier:
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"

    async def send_message(self, text: str) -> bool:
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": "HTML"
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(self.api_url, json=payload)
                response.raise_for_status()
                logger.info("Notification Telegram envoyée avec succès.")
                return True
            except httpx.HTTPError as e:
                logger.error(f"Échec de l'envoi Telegram : {e}")
                return False