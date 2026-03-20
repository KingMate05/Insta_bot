from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException
import pyperclip
import os
import time
import shutil

DOSSIER_VIDEOS = r"F:\User\image\Insta_viral\vidéo"
DOSSIER_POSTED = r"F:\User\image\Insta_viral\posted"
COVER_PATH = r"F:\User\image\Insta_viral\miniature.jpg"
MAX_VIDEOS = 3

CAPTION_TEXT = """📈🇯🇵この速度に達すると、もはや陸上を移動しているのではなく、音速で移動していることになります🚀🌍 このシミュレーションは、マッハ1、つまり時速約1,330kmで日本を超音速鉄道で旅するとどのような感じになるかを視覚化したものです。現在、日本の最速列車は約時速320kmで運行されており..."""

os.makedirs(DOSSIER_POSTED, exist_ok=True)


def get_video_files(folder, limit=None):
    files = []
    for nom in os.listdir(folder):
        if nom.lower().endswith(".mp4"):
            files.append(os.path.join(folder, nom))

    files.sort()  # tri simple pour garder un ordre stable

    if limit is not None:
        files = files[:limit]

    return files


def click_xpath(wait, driver, xpath, timeout=15, js_fallback=True):
    element = WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((By.XPATH, xpath))
    )
    try:
        WebDriverWait(driver, timeout).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        element.click()
    except Exception:
        if js_fallback:
            driver.execute_script("arguments[0].click();", element)
        else:
            raise
    return element


def optional_ok(driver):
    buttons = driver.find_elements(By.XPATH, "//button[contains(., 'OK') or contains(., 'Ok')]")
    if buttons:
        try:
            buttons[0].click()
            print("Bouton OK cliqué")
        except Exception:
            driver.execute_script("arguments[0].click();", buttons[0])
            print("Bouton OK cliqué via JS")
    else:
        print("Pas de bouton OK, on continue")


def upload_video_file(driver, video_path):
    file_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
    if not file_inputs:
        raise Exception("Aucun input file trouvé pour la vidéo")
    file_inputs[0].send_keys(video_path)


def upload_cover_file(driver, cover_path):
    file_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")

    for inp in file_inputs:
        accept = inp.get_attribute("accept") or ""
        if "image" in accept:
            inp.send_keys(cover_path)
            print("Image de couverture envoyée")
            return

    if len(file_inputs) >= 2:
        file_inputs[-1].send_keys(cover_path)
        print("Image de couverture envoyée via dernier input")
        return

    raise Exception("Impossible de trouver l'input de couverture")


def fill_caption(driver, caption_text):
    caption_box = WebDriverWait(driver, 15).until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//div[@role='textbox' and @contenteditable='true']"
        ))
    )

    caption_box.click()
    time.sleep(0.3)
    caption_box.send_keys(Keys.CONTROL, "a")
    caption_box.send_keys(Keys.BACKSPACE)

    pyperclip.copy(caption_text)
    time.sleep(0.2)
    caption_box.send_keys(Keys.CONTROL, "v")


def attendre_confirmation_publication(driver, timeout=180):
    """
    Attend le message de confirmation de publication.
    """
    return WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located((
            By.XPATH,
            "//h3[contains(., 'partagé') or contains(., 'partagée') or contains(., 'shared')]"
        ))
    )


def attendre_zone_legende(driver, timeout=30):
    """
    Attend que la zone de légende soit prête.
    """
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//div[@role='textbox' and @contenteditable='true']"
        ))
    )


def attendre_inputs_file(driver, minimum=1, timeout=20):
    """
    Attend qu'au moins 'minimum' input[type=file] soient présents.
    """
    def condition(d):
        elements = d.find_elements(By.CSS_SELECTOR, "input[type='file']")
        return elements if len(elements) >= minimum else False

    return WebDriverWait(driver, timeout).until(condition)


def publier_video(driver, wait, video_path, cover_path, caption_text):
    print(f"Début publication : {os.path.basename(video_path)}")

    # 1. Arriver sur Instagram
    driver.get("https://www.instagram.com")

    # Attendre que l'UI principale soit chargée
    WebDriverWait(driver, 30).until(
        EC.presence_of_element_located((
            By.XPATH,
            "//span[text()='Créer' or text()='Create']"
        ))
    )

    # 2. Cliquer sur "Créer"
    click_xpath(
        wait,
        driver,
        "//span[text()='Créer' or text()='Create']/ancestor::*[self::div or self::button][1]",
        timeout=20
    )

    # 3. Cliquer sur "Publication"
    click_xpath(
        wait,
        driver,
        "//a[.//span[text()='Publication' or text()='Post']]",
        timeout=20
    )

    # 4. Attendre l'input file puis envoyer la vidéo
    attendre_inputs_file(driver, minimum=1, timeout=20)
    upload_video_file(driver, video_path)
    print("Vidéo envoyée")

    # 5. Popup OK éventuelle
    optional_ok(driver)

    # 6. Attendre que le premier bouton Suivant soit vraiment dispo
    next_xpath = "//div[@role='button'][.='Suivant' or .='Next']"

    click_xpath(
        wait,
        driver,
        next_xpath,
        timeout=60
    )
    print("Premier clic sur Suivant effectué")

    # 7. Étape couverture éventuelle
    # On essaie seulement si la zone / l'input de cover apparaît.
    try:
        # Petit délai fonctionnel très court pour laisser l'étape suivante se monter
        WebDriverWait(driver, 10).until(
            lambda d: (
                len(d.find_elements(By.CSS_SELECTOR, "input[type='file']")) >= 1
                or len(d.find_elements(By.XPATH, "//div[@role='button'][contains(., 'Sélectionner sur l’ordinateur') or contains(., 'Select from computer')]")) >= 1
                or len(d.find_elements(By.XPATH, "//div[@role='textbox' and @contenteditable='true']")) >= 1
            )
        )

        # Si la zone de légende est déjà là, ça veut dire qu'on a sauté l'étape cover
        caption_boxes = driver.find_elements(By.XPATH, "//div[@role='textbox' and @contenteditable='true']")

        if not caption_boxes:
            try:
                upload_cover_file(driver, cover_path)
                print("Image de couverture envoyée")

                click_xpath(
                    wait,
                    driver,
                    next_xpath,
                    timeout=30
                )
                print("Deuxième clic sur Suivant effectué")
            except Exception as e:
                print("Étape couverture ignorée ou non disponible :", e)

    except TimeoutException:
        print("Aucune étape couverture détectée, on continue")

    # 8. Attendre la zone de légende
    attendre_zone_legende(driver, timeout=30)
    fill_caption(driver, caption_text)
    print("Légende insérée")

    # 9. Cliquer sur Partager
    share_xpath = "//div[@role='button'][.='Partager' or .='Share']"

    click_xpath(
        wait,
        driver,
        share_xpath,
        timeout=30
    )
    print("Clic sur Partager effectué")

    # 10. Attendre la vraie confirmation
    attendre_confirmation_publication(driver, timeout=180)

    print(f"Publication confirmée pour : {os.path.basename(video_path)}")
    
    
    
def main():
    options = Options()
    options.add_argument(r"--user-data-dir=F:\selenium\chrome-instagram")

    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 15)

    try:
        videos = get_video_files(DOSSIER_VIDEOS, MAX_VIDEOS)

        if not videos:
            print("Aucune vidéo à publier.")
            return

        print(f"{len(videos)} vidéo(s) trouvée(s).")

        for video_path in videos:
            print(f"\nPublication de : {video_path}")

            try:
                publier_video(driver, wait, video_path, COVER_PATH, CAPTION_TEXT)

                # Déplacement après succès
                destination = os.path.join(DOSSIER_POSTED, os.path.basename(video_path))
                shutil.move(video_path, destination)
                print(f"Vidéo déplacée vers : {destination}")

            except Exception as e:
                print(f"Erreur pendant la publication de {video_path} : {e}")
                print("La vidéo reste dans le dossier pour réessai.")

    finally:
        input("Appuie sur Entrée pour fermer...")
        driver.quit()


if __name__ == "__main__":
    main()