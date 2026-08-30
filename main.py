from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
import pyperclip
import random
import os
import sys
import time
import shutil

PROFILS = {
    "profilviral": {
        "chrome_profile": r"F:\selenium\profil_viral",
        "videos": r"F:\User\image\Insta_viral\vidéo",
        "posted": r"F:\User\image\Insta_viral\posted",
        "cover": r"F:\User\image\Insta_viral\miniature.jpg",
        "caption": """📈🇯🇵この速度に達すると、もはや陸上を移動しているのではなく、音速で移動していることになります🚀🌍 このシミュレーションは、マッハ1、つまり時速約1,330kmで日本を超音速鉄道で旅するとどのような感じになるかを視覚化したものです。現在、日本の最速列車は約時速320kmで運行されており..."""
    },
    "ecommanette": {
        "chrome_profile": r"F:\selenium\Ecom_manette",
        "videos": r"F:\User\image\EcomInsta\video",
        "posted": r"F:\User\image\EcomInsta\posted",
        "cover": r"F:\User\image\EcomInsta\miniature.png",
        "caption": """If you’re a fan of mobile FPS games, you need to see this Gamepad 🕹️🎮🔥#callofdutymobile #pubgmobile #gamepad #gaming #mobilegaming"""
    }
}

MAX_VIDEOS = 3
print("VERSION TEST - 25/03/2026")

def get_config_from_args():
    if len(sys.argv) < 2:
        print("Usage : python bot.py <profil>")
        print("Profils disponibles :", ", ".join(PROFILS.keys()))
        sys.exit(1)

    profil = sys.argv[1].lower()

    if profil not in PROFILS:
        print(f"Profil inconnu : {profil}")
        print("Profils disponibles :", ", ".join(PROFILS.keys()))
        sys.exit(1)

    return profil, PROFILS[profil]

def reset_instagram_state(driver, timeout=20):
    driver.get("https://www.instagram.com/")
    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )
    WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((By.TAG_NAME, "body"))
    )

def setup_profil(chrome_profile):
    options = Options()
    options.add_argument(f"--user-data-dir={chrome_profile}")

    driver = webdriver.Chrome(options=options)

    driver.get("https://www.instagram.com")

    print("Connecte-toi manuellement au compte Instagram.")
    print("Puis appuie sur Entrée pour fermer...")

    input()

    driver.quit()


def reveal_sidebar(driver, timeout=10):
    wait = WebDriverWait(driver, timeout)

    create_icon_xpath = "//a[@role='link' and .//svg[@aria-label='Nouvelle publication' or @aria-label='New post']]"
    create_text_xpath = "//span[text()='Créer' or text()='Create']"

    # Page prête
    wait.until(lambda d: d.execute_script("return document.readyState") == "complete")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

    # Si le texte est déjà visible, rien à faire
    visible_text = driver.find_elements(By.XPATH, create_text_xpath)
    if visible_text:
        print("Sidebar déjà déployée")
        return True

    # Si le bouton icône existe déjà, inutile de forcer la sidebar
    icon_buttons = driver.find_elements(By.XPATH, create_icon_xpath)
    if icon_buttons:
        print("Bouton création déjà présent sans sidebar déployée")
        return True

    # Tentative de hover pour déployer la sidebar
    try:
        body = driver.find_element(By.TAG_NAME, "body")
        ActionChains(driver).move_to_element_with_offset(body, 5, 200).perform()
        print("Hover effectué pour révéler la sidebar")
    except Exception as e:
        print(f"Erreur pendant le hover : {e}")

    # Re-test rapide après hover
    try:
        wait.until(
            lambda d: len(d.find_elements(By.XPATH, create_text_xpath)) > 0
            or len(d.find_elements(By.XPATH, create_icon_xpath)) > 0
        )
        print("Sidebar ou bouton création détecté après hover")
        return True
    except TimeoutException:
        print("Sidebar non révélée après hover")
        return False
    
    
def get_create_button(driver, timeout=20):
    wait = WebDriverWait(driver, timeout)

    create_icon_xpath = "//a[@role='link' and .//svg[@aria-label='Nouvelle publication' or @aria-label='New post']]"
    create_text_xpath = "//span[text()='Créer' or text()='Create']/ancestor::a[1] | //span[text()='Créer' or text()='Create']/ancestor::*[self::div or self::button][1]"

    wait.until(lambda d: d.execute_script("return document.readyState") == "complete")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

    # 1. Essayer directement le bouton icône
    buttons = driver.find_elements(By.XPATH, create_icon_xpath)
    for btn in buttons:
        if btn.is_displayed():
            return btn

    # 2. Essayer le bouton texte si visible
    buttons = driver.find_elements(By.XPATH, create_text_xpath)
    for btn in buttons:
        if btn.is_displayed():
            return btn

    # 3. Tenter de révéler la sidebar puis réessayer
    reveal_sidebar(driver, timeout=10)

    buttons = driver.find_elements(By.XPATH, create_icon_xpath)
    for btn in buttons:
        if btn.is_displayed():
            return btn

    buttons = driver.find_elements(By.XPATH, create_text_xpath)
    for btn in buttons:
        if btn.is_displayed():
            return btn

    # 4. Dernier fallback avec wait
    return wait.until(
        EC.element_to_be_clickable((By.XPATH, create_icon_xpath))
    )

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


def upload_video_file(driver, video_path, timeout=20):
    wait = WebDriverWait(driver, timeout)

    def get_video_input(d):
        inputs = d.find_elements(By.CSS_SELECTOR, "input[type='file']")
        for inp in inputs:
            accept = (inp.get_attribute("accept") or "").lower()
            if "video" in accept:
                return inp
        return inputs[0] if inputs else False

    file_input = wait.until(get_video_input)
    file_input.send_keys(video_path)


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

def click_publication_if_needed(driver, wait, timeout=10):
    xpaths = [
        "//span[text()='Publication']/ancestor::*[self::a or self::button or @role='button'][1]",
        "//span[text()='Post']/ancestor::*[self::a or self::button or @role='button'][1]",
        "//span[text()='Reel']/ancestor::*[self::a or self::button or @role='button'][1]",
    ]

    for xpath in xpaths:
        elements = driver.find_elements(By.XPATH, xpath)
        for element in elements:
            if element.is_displayed():
                try:
                    element.click()
                except Exception:
                    driver.execute_script("arguments[0].click();", element)
                print(f"Bouton trouvé et cliqué : {xpath}")
                return True

    raise Exception("Impossible de trouver un bouton Publication / Post / Reel")


def click_select_format(driver, timeout=25):
    wait = WebDriverWait(driver, timeout)

    # On attend qu'une boîte de dialogue soit bien là
    wait.until(EC.presence_of_element_located((By.XPATH, "//div[@role='dialog']")))

    candidate_xpaths = [
        "//div[@role='dialog']//*[name()='svg' and (@aria-label='Sélectionner un format' or @aria-label='Select crop' or @aria-label='Select format')]/ancestor::button[1]",
        "//div[@role='dialog']//*[name()='svg' and (@aria-label='Sélectionner un format' or @aria-label='Select crop' or @aria-label='Select format')]/ancestor::*[@role='button'][1]",
        "//div[@role='dialog']//*[@aria-label='Sélectionner un format' or @aria-label='Select crop' or @aria-label='Select format']/ancestor::button[1]",
        "//div[@role='dialog']//*[@aria-label='Sélectionner un format' or @aria-label='Select crop' or @aria-label='Select format']/ancestor::*[@role='button'][1]",
        "//div[@role='dialog']//*[text()='Sélectionner un format' or text()='Select crop' or text()='Select format']/ancestor::button[1]",
        "//div[@role='dialog']//*[text()='Sélectionner un format' or text()='Select crop' or text()='Select format']/ancestor::*[@role='button'][1]",
    ]

    end_time = time.time() + timeout
    last_error = None

    while time.time() < end_time:
        for xpath in candidate_xpaths:
            try:
                elements = driver.find_elements(By.XPATH, xpath)

                for element in elements:
                    try:
                        if not element.is_displayed():
                            continue

                        driver.execute_script(
                            "arguments[0].scrollIntoView({block:'center', inline:'center'});",
                            element
                        )
                        time.sleep(0.2)

                        try:
                            wait.until(lambda d: element.is_enabled() and element.is_displayed())
                        except:
                            continue

                        try:
                            element.click()
                        except:
                            driver.execute_script("arguments[0].click();", element)

                        return True

                    except StaleElementReferenceException:
                        continue

            except Exception as e:
                last_error = e
                continue

        time.sleep(0.5)

    raise TimeoutException(
        f"Bouton 'Sélectionner un format' introuvable ou non cliquable. Dernière erreur : {last_error}"
    )


def attendre_interface_post_upload(driver, timeout=30):
    wait = WebDriverWait(driver, timeout)

    candidats = [
        "//div[@role='dialog']//*[name()='svg' and (@aria-label='Sélectionner un format' or @aria-label='Select crop' or @aria-label='Select format')]",
        "//div[@role='dialog']//span[text()='Original' or text()='Original']",
        "//div[@role='dialog']//div[@role='button'][.//text()[contains(., 'Suivant') or contains(., 'Next')]]",
    ]

    def condition(d):
        for xpath in candidats:
            els = d.find_elements(By.XPATH, xpath)
            for el in els:
                try:
                    if el.is_displayed():
                        return True
                except:
                    pass
        return False

    wait.until(condition)
    
  
def click_original_format(driver, timeout=15):
    wait = WebDriverWait(driver, timeout)

    xpath = (
        "//div[@role='dialog']//span[contains(normalize-space(), 'Original')]"
        "/ancestor::*[@role='button'][1]"
    )

    element = wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)
    time.sleep(0.2)

    try:
        wait.until(EC.element_to_be_clickable((By.XPATH, xpath))).click()
    except:
        driver.execute_script("arguments[0].click();", element) 
        
def click_share(driver, timeout=30):
    wait = WebDriverWait(driver, timeout)

    xpath = (
        "//div[@role='dialog']//*[@role='button' and "
        "(.//text()[normalize-space()='Partager'] or .//text()[normalize-space()='Share'])]"
    )

    element = wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)

    try:
        wait.until(EC.element_to_be_clickable((By.XPATH, xpath))).click()
    except:
        driver.execute_script("arguments[0].click();", element)
        
        

def story():
    
    #video random
    dossier = r"F:\User\image\EcomInsta\posted"

    videos = [f for f in os.listdir(dossier) if f.endswith((".mp4", ".avi", ".mov", ".mkv"))]

    video_random = random.choice(videos)

    print(video_random)
    
            
    
def publier_video(driver, wait, video_path, cover_path, caption_text):
    print(f"Début publication : {os.path.basename(video_path)}")

    # 1. Arriver sur Instagram
    driver.get("https://www.instagram.com")
    WebDriverWait(driver, 30).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )

    WebDriverWait(driver, 30).until(
        EC.presence_of_element_located((By.TAG_NAME, "body"))
    )   
     # Optionnel mais utile pour garder le layout desktop stable
    driver.set_window_size(1400, 1000)
    
    story

    # # 2. Trouver directement le bouton "Créer"
    # create_button = get_create_button(driver, timeout=20)
    # driver.execute_script("arguments[0].click();", create_button)
    # print("Clic sur Créer effectué")    
    
    # print("Étape 3 : clic sur Publication")

    # try:
    #     attendre_inputs_file(driver, minimum=1, timeout=5)
    #     print("Input file déjà présent")
    # except TimeoutException:
    #     print("Pas d'input file direct, on cherche Publication/Reel")
    #     click_publication_if_needed(driver, wait, timeout=10)
    #     attendre_inputs_file(driver, minimum=1, timeout=20)

    # upload_video_file(driver, video_path)
    # print("Vidéo envoyée")
    # # 5. Popup OK éventuelle
    # optional_ok(driver)
    
    # attendre_interface_post_upload(driver, timeout=30)


    
    # #clic sur le boutton de selection de format 
    # click_select_format(driver, timeout=20)

    
    # #clic sur le boutton format original
    # click_original_format(driver, timeout=15)
    
    # # 6. Attendre que le premier bouton Suivant soit vraiment dispo
    # next_xpath = (
    #     "//div[@role='dialog']//*[@role='button' and "
    #     "(.//text()[normalize-space()='Suivant'] or .//text()[normalize-space()='Next'])]"
    # )
    # click_xpath(
    #     wait,
    #     driver,
    #     next_xpath,
    #     timeout=60
    # )
    # print("Premier clic sur Suivant effectué")

    # # 7. Étape couverture éventuelle
    # # On essaie seulement si la zone / l'input de cover apparaît.
    # try:
    #     # Petit délai fonctionnel très court pour laisser l'étape suivante se monter
    #     WebDriverWait(driver, 10).until(
    #         lambda d: (
    #             len(d.find_elements(By.CSS_SELECTOR, "input[type='file']")) >= 1
    #             or len(d.find_elements(By.XPATH, "//div[@role='button'][contains(., 'Sélectionner sur l’ordinateur') or contains(., 'Select from computer')]")) >= 1
    #             or len(d.find_elements(By.XPATH, "//div[@role='textbox' and @contenteditable='true']")) >= 1
    #         )
    #     )

    #     # Si la zone de légende est déjà là, ça veut dire qu'on a sauté l'étape cover
    #     caption_boxes = driver.find_elements(By.XPATH, "//div[@role='textbox' and @contenteditable='true']")

    #     if not caption_boxes:
    #         try:
    #             upload_cover_file(driver, cover_path)
    #             print("Image de couverture envoyée")

    #             click_xpath(
    #                 wait,
    #                 driver,
    #                 next_xpath,
    #                 timeout=30
    #             )
    #             print("Deuxième clic sur Suivant effectué")
    #         except Exception as e:
    #             print("Étape couverture ignorée ou non disponible :", e)

    # except TimeoutException:
    #     print("Aucune étape couverture détectée, on continue")

    # # 8. Attendre la zone de légende
    # attendre_zone_legende(driver, timeout=30)
    # fill_caption(driver, caption_text)
    # print("Légende insérée")

    # # 9. Cliquer sur Partager
    # click_share(driver, timeout=30)

    # print("Clic sur Partager effectué")

    # # 10. Attendre la vraie confirmation
    # attendre_confirmation_publication(driver, timeout=180)
    # reset_instagram_state(driver)
    # print(f"Publication confirmée pour : {os.path.basename(video_path)}")
    

    
    
    
def main():
    profil_nom, config = get_config_from_args()


     # MODE SETUP
    if "--setup" in sys.argv:
        setup_profil(config["chrome_profile"])
        return
    
    dossier_videos = config["videos"]
    dossier_posted = config["posted"]
    cover_path = config["cover"]
    chrome_profile = config["chrome_profile"]
    caption_text = config["caption"]

    os.makedirs(dossier_posted, exist_ok=True)

    options = Options()
    options.add_argument(f"--user-data-dir={chrome_profile}")

    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 15)

    try:
        videos = get_video_files(dossier_videos, MAX_VIDEOS)

        if not videos:
            print(f"Aucune vidéo à publier pour le profil : {profil_nom}")
            return

        print(f"Profil utilisé : {profil_nom}")
        print(f"{len(videos)} vidéo(s) trouvée(s).")

        for video_path in videos:
            print(f"\nPublication de : {video_path}")

            try:
                print("Vidéo à publier :", video_path)
                print("Existe ?", os.path.exists(video_path))
                publier_video(driver, wait, video_path, cover_path, caption_text)
                destination = os.path.join(dossier_posted, os.path.basename(video_path))
                shutil.move(video_path, destination)
                print(f"Vidéo déplacée vers : {destination}")

            except Exception as e:
                print(f"Erreur pendant la publication de {video_path} : {e}")
                print("La vidéo reste dans le dossier pour réessai.")

    finally:
        input("fefe")
        driver.quit()


if __name__ == "__main__":
    main()