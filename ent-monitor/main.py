import os
import asyncio
from dotenv import load_dotenv
#from scraper.ent_scraper import ENTScraper
from storage.database import FirebaseStorage
from notifier.telegram import TelegramNotifier
from utils.logger import get_logger
from scraper.ent_scraper_v2 import ENTScraper
# Charge les variables du fichier .env (utile pour le test en local)
load_dotenv()
logger = get_logger(__name__)

def compare_notes(old_notes: dict, new_notes: dict) -> list:
    """Compare les dictionnaires et retourne une liste des changements."""
    changes = []
    
    for module, new_note in new_notes.items():
        if module not in old_notes:
            changes.append(f"🆕 <b>Nouveau module/note :</b>\n{module} : {new_note}")
        elif old_notes[module] != new_note:
            changes.append(f"🔄 <b>Note modifiée :</b>\n{module} : <s>{old_notes[module]}</s> ➡️ {new_note}")
            
    return changes

async def main():
    logger.info("Démarrage du script de monitoring ENT...")
    
    # 1. Initialisation des composants
    scraper = ENTScraper(
        username=os.getenv("ENT_USERNAME"),
        password=os.getenv("ENT_PASSWORD")
    )
    
    storage = FirebaseStorage(db_url=os.getenv("FIREBASE_DB_URL"))
    
    notifier = TelegramNotifier(
        bot_token=os.getenv("TELEGRAM_BOT_TOKEN"),
        chat_id=os.getenv("TELEGRAM_CHAT_ID")
    )

    try:
        # 2. Récupérer les nouvelles notes sur l'ENT
        current_notes = await scraper.get_current_notes()
        if not current_notes:
            logger.warning("Aucune note trouvée sur la page (Vérifie tes sélecteurs HTML).")
            return

        # 3. Récupérer les anciennes notes sur Firebase
        saved_notes = await storage.get_saved_notes()

        # 4. Comparer les deux
        changes = compare_notes(saved_notes, current_notes)

        # 5. Agir selon le résultat
        if changes:
            logger.info(f"{len(changes)} changement(s) détecté(s) !")
            
            # Formatage du message final
            message = "🎓 <b>Mise à jour de tes notes ENT !</b>\n\n"
            message += "\n\n".join(changes)
            
            # Envoyer sur Telegram
            success = await notifier.send_message(message)
            
            # Si le message est bien envoyé, on met à jour la base de données
            if success:
                await storage.update_notes(current_notes)
        else:
            logger.info("Aucun changement détecté. À la prochaine !")

    except Exception as e:
        logger.error(f"Une erreur critique est survenue : {e}")

if __name__ == "__main__":
    asyncio.run(main())