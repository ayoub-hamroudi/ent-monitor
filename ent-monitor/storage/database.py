import httpx
from utils.logger import get_logger

logger = get_logger(__name__)

class FirebaseStorage:
    def __init__(self, db_url: str):
        # On s'assure qu'il n'y a pas de slash à la fin de l'URL
        self.db_url = db_url.rstrip('/')

    async def get_saved_notes(self) -> dict:
        url = f"{self.db_url}/notes.json"
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
            return data if data else {}

    async def update_notes(self, notes: dict) -> None:
        url = f"{self.db_url}/notes.json"
        
        async with httpx.AsyncClient() as client:
            response = await client.put(url, json=notes)
            response.raise_for_status()
            logger.info("Base de données Firebase mise à jour avec succès.")