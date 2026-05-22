from bs4 import BeautifulSoup

try:
    with open("debug_page_notes.html", "r", encoding="utf-8") as f:
        html = f.read()
except FileNotFoundError:
    print("Fichier debug_page_notes.html introuvable.")
    exit()

soup = BeautifulSoup(html, 'html.parser')
print("\n=== ANALYSE DE LA PAGE ===")

# 1. Chercher tous les liens qui pourraient mener aux notes
print("Liens trouvés avec 'Master' ou 'CMBGD' :")
found = False
for a in soup.find_all('a'):
    if "Master" in a.text or "CMBGD" in a.text:
        print(f" -> Texte: '{a.text.strip()}' | href: '{a.get('href')}'")
        found = True
if not found:
    print(" -> Aucun lien trouvé. Le nom est peut-être différent ?")

# 2. Chercher le tableau des notes
print("\nAnalyse du tableau :")
tables = soup.find_all('table')
print(f"Nombre de tables trouvées : {len(tables)}")
for i, table in enumerate(tables):
    rows = table.find_all('tr')
    print(f"Table {i+1} a {len(rows)} lignes.")
    if len(rows) > 0:
        cols = rows[0].find_all(['td', 'th'])
        print(f"  Aperçu 1ère ligne : {[c.text.strip()[:10] for c in cols]}")