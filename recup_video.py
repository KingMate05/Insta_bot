from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import random
import requests
import os


username = "fnke.you"   # compte Instagram ciblé
dossier_sortie = "videos_instagram"


options = Options()
options.add_argument(r"--user-data-dir=F:\selenium\chrome-instagram")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 10)

xpath_posts = "//a[contains(@href, '/p/') or contains(@href, '/reel/')]"

liens = []
liens_vus = set()


def recuperer_liens():
    elements = driver.find_elements(By.XPATH, xpath_posts)

    for el in elements:
        href = el.get_attribute("href")

        if href and ("/p/" in href or "/reel/" in href):
            if href not in liens_vus:
                liens_vus.add(href)
                liens.append(href)





def charger_tous_les_posts(max_tours=30, max_sans_changement=3):
    hauteur_precedente = driver.execute_script("return document.body.scrollHeight")
    sans_changement = 0

    # récupération initiale
    recuperer_liens()
    print(f"Liens récupérés au départ : {len(liens)}")

    for i in range(max_tours):
        nb_avant = len(liens)
        print(f"Tour {i+1} | liens avant scroll : {nb_avant}")

        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

        # on récupère plusieurs fois après le scroll
        for _ in range(4):
            time.sleep(1)
            recuperer_liens()

        nouvelle_hauteur = driver.execute_script("return document.body.scrollHeight")
        nb_apres = len(liens)

        print(f"Tour {i+1} | liens après scroll : {nb_apres}")

        if nouvelle_hauteur == hauteur_precedente and nb_apres == nb_avant:
            sans_changement += 1
            print(f"Aucun nouveau lien ({sans_changement}/{max_sans_changement})")
        else:
            sans_changement = 0

        hauteur_precedente = nouvelle_hauteur

        if sans_changement >= max_sans_changement:
            print("Fin du chargement détectée.")
            break


def recuperer_src_video():
    try:
        video = wait.until(
            EC.presence_of_element_located((By.TAG_NAME, "video"))
        )
        src = video.get_attribute("src")

        if src:
            print("Lien vidéo trouvé")
            return src
        else:
            print("La balise vidéo est trouvée mais pas de src")
            return None

    except:
        print("Vidéo non trouvée sur la page")
        return None


def telecharger_video(url_video, url_post):
    os.makedirs(dossier_sortie, exist_ok=True)

    nom_fichier = url_post.rstrip("/").split("/")[-1] + ".mp4"
    chemin_fichier = os.path.join(dossier_sortie, nom_fichier)

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Referer": "https://www.instagram.com/"
    }

    try:
        response = requests.get(url_video, headers=headers, stream=True, timeout=30)

        if response.status_code == 200:
            with open(chemin_fichier, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            print(f"Vidéo téléchargée : {chemin_fichier}")
        else:
            print(f"Échec téléchargement, code HTTP : {response.status_code}")

    except Exception as e:
        print("Erreur téléchargement :", e)


# -------------------- Lancement --------------------

driver.get(f"https://www.instagram.com/{username}/")

# try:
#     wait.until(
#         EC.presence_of_all_elements_located((By.XPATH, xpath_posts))
#     )
#     print("Posts trouvés")
# except:
#     print("Aucun post trouvé au chargement")

# time.sleep(2)

# charger_tous_les_posts()

# print("\n--- Tous les liens récupérés ---")
# for lien in liens:
#     print(lien)

# print(f"\nNombre total de liens récupérés : {len(liens)}")

# if liens:
#     lien_random = random.choice(liens)
#     print(f"\nPost choisi aléatoirement : {lien_random}")

#     driver.get(lien_random)

#     src_video = recuperer_src_video()

#     if src_video:
#         print("URL vidéo :", src_video)
#         telecharger_video(src_video, lien_random)
#     else:
#         print("Impossible de télécharger : aucun lien vidéo trouvé")
# else:
#     print("Aucun lien récupéré")


input("Appuie sur Entrée pour fermer...")
driver.quit()