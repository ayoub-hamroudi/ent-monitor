from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from utils.logger import get_logger

logger = get_logger(__name__)

class ENTScraper:
    def __init__(self, username: str, password: str):
        # .strip() nettoie les éventuels espaces ou sauts de ligne invisibles
        self.username = username.strip()
        self.password = password.strip()
        self.notes_url = "https://entv26.univh2c.ma/dossierPedago/notes"

    async def get_current_notes(self) -> dict:
        logger.info("Démarrage du scraper - VERSION A JOUR")
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                await page.goto(self.notes_url, timeout=60000)
                
                # On attend que la page de redirection (CAS) finisse de charger
                await page.wait_for_load_state("networkidle", timeout=60000)
                
                # On vérifie physiquement si le champ "Identifiant" est à l'écran
                username_field = page.locator('#username')
                
                if await username_field.count() > 0:
                    logger.info("Page de connexion CAS détectée. Saisie des identifiants...")
                    await username_field.fill(self.username)
                    await page.fill('#password', self.password)
                    
                    # CLIC EXPLICITE au lieu de la touche Entrée pour éviter le gel de Playwright
                    logger.info("Clic sur le bouton de connexion...")
                    bouton_connexion = page.locator('button[type="submit"], input[type="submit"], [name="submit"]').first
                    await bouton_connexion.click()
                    
                    # On attend le retour vers l'ENT après la connexion
                    await page.wait_for_load_state("networkidle", timeout=60000)
                else:
                    logger.info("Pas de page de connexion détectée, on passe à la suite.")
                
                # On retourne sur la page des notes au cas où la redirection ne s'est pas faite
                await page.goto(self.notes_url, timeout=60000)
                
                logger.info("Recherche du lien contenant 'Master'...")
                master_link = page.locator('a:has-text("Master")').first
                
                await master_link.wait_for(state="visible", timeout=60000)
                await master_link.scroll_into_view_if_needed()
                await master_link.click(timeout=60000)
                
                await page.wait_for_load_state("networkidle", timeout=60000)
                
                html = await page.content()
                return self._parse_html(html)
            
            except Exception as e:
                logger.error(f"Erreur fatale détectée : {e}")
                await page.screenshot(path="debug_error.png")
                return {}
            finally:
                await browser.close()

    def _parse_html(self, html: str) -> dict:
        soup = BeautifulSoup(html, 'html.parser')
        notes_dict = {}
        for table in soup.find_all('table'):
            for row in table.find_all('tr'):
                cols = row.find_all('td')
                if len(cols) >= 6:
                    libelle = cols[2].text.strip()
                    valeur = cols[5].text.strip() or cols[3].text.strip()
                    if libelle and libelle not in ["Libellé", "Année", "Code"] and any(char.isdigit() for char in valeur):
                        notes_dict[libelle] = valeur
        return notes_dict
