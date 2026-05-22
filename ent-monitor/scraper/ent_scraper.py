from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from utils.logger import get_logger

logger = get_logger(__name__)

class ENTScraper:
    def __init__(self, username: str, password: str):
        self.username = username
        self.password = password
        self.notes_url = "https://entv26.univh2c.ma/dossierPedago/notes"

    async def get_current_notes(self) -> dict:
        logger.info("Démarrage du scraper avec navigation robuste...")
        async with async_playwright() as p:
            # Lancement du navigateur (headless=True pour GitHub Actions)
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                # 1. Connexion
                await page.goto(self.notes_url, timeout=60000)
                if "login" in page.url or "auth" in page.url:
                    await page.fill('#username', self.username)
                    await page.fill('#password', self.password)
                    await page.press('#password', 'Enter')
                    # Attendre que la page principale soit chargée après login
                    await page.wait_for_load_state("networkidle", timeout=60000)
                
                # 2. Navigation et Clic robuste
                await page.goto(self.notes_url, timeout=60000)
                
                logger.info("Recherche et clic sur le lien Master...")
                
                # CORRECTION : Sélecteur plus flexible et attente explicite
                master_link = page.locator('a:has-text("Master")').first
                
                # On attend que l'élément soit présent dans le DOM pendant 60s
                await master_link.wait_for(state="visible", timeout=60000)
                await master_link.scroll_into_view_if_needed()
                await master_link.click(timeout=60000)
                
                # Attendre le chargement complet des notes après le clic
                await page.wait_for_load_state("networkidle", timeout=60000)
                
                html = await page.content()
                return self._parse_html(html)
            
            except Exception as e:
                logger.error(f"Erreur fatale : {e}")
                # Screenshot pour débogage post-mortem
                await page.screenshot(path="debug_final_fail.png")
                return {}
            finally:
                await browser.close()

    def _parse_html(self, html: str) -> dict:
        soup = BeautifulSoup(html, 'html.parser')
        notes_dict = {}
        
        # On parcourt toutes les tables trouvées sur la page
        for table in soup.find_all('table'):
            for row in table.find_all('tr'):
                cols = row.find_all('td')
                
                # Condition de sélection des lignes de données (notes)
                if len(cols) >= 6:
                    libelle = cols[2].text.strip()
                    # On tente de récupérer la note (colonne 3 ou 5)
                    note_s1 = cols[3].text.strip()
                    note_s2 = cols[5].text.strip()
                    
                    if libelle and libelle not in ["Libellé", "Année", "Code"]:
                        valeur = note_s2 if note_s2 else note_s1
                        # On ne garde que les lignes avec une note significative
                        if valeur and any(char.isdigit() for char in valeur):
                            notes_dict[libelle] = valeur
                            logger.info(f"Note extraite -> {libelle}: {valeur}")
        
        return notes_dict