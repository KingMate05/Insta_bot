from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
from selenium.webdriver.common.keys import Keys
import pyperclip
from selenium.common.exceptions import TimeoutException

options = Options()
options.add_argument(r"--user-data-dir=F:\selenium\chrome-instagram")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 15)

driver.get("https://www.instagram.com")

# 1. Cliquer sur "Créer"
create_button = wait.until(
    EC.element_to_be_clickable((
        By.XPATH,
        "//span[text()='Créer' or text()='Create']/ancestor::*[self::div or self::button][1]"
    ))
)
create_button.click()

# 2. Cliquer sur "Publication"
publication_button = wait.until(
    EC.element_to_be_clickable((
        By.XPATH,
        "//a[.//span[text()='Publication' or text()='Post']]"
    ))
)
publication_button.click()

# 3. Attendre l'input file (IMPORTANT)
file_input = wait.until(
    EC.presence_of_element_located((
        By.XPATH,
        "//input[@type='file']"
    ))
)

# 4. Envoyer le fichier (chemin absolu obligatoire)
file_path = r"F:\User\PROJET\INSTA_BOT\SnapInsta.to_AQM9ZnzfZSx0ngDESK_5jTVV-OdHE4cZMphKA1Q3jBwQhOuqKrS12aARfbITAREPUStytwF5VbWJXFceRCOwH7lO.mp4"
file_input.send_keys(file_path)

# (optionnel) attendre un peu pour voir le résultat
time.sleep(5)

try:
    ok_button = WebDriverWait(driver, 3).until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//button[text()='OK']"
        ))
    )
    ok_button.click()
    print("Bouton OK cliqué")

except TimeoutException:
    print("Pas de bouton OK, on continue")

next_button = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable((
        By.XPATH,
        "//div[text()='Suivant' or text()='Next']"
    ))
)
next_button.click()



cover_path = r"F:\User\PROJET\INSTA_BOT\miniature.jpg"

file_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")


for inp in file_inputs:
    accept = inp.get_attribute("accept") or ""
    if "image" in accept:
        inp.send_keys(cover_path)
        cover_sent = True
        print("Image de couverture envoyée")
        break

next_button = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable((
        By.XPATH,
        "//div[@role='button'][.='Suivant' or .='Next']"
    ))
)
next_button.click()   

caption_text = """📈🇯🇵この速度に達すると、もはや陸上を移動しているのではなく、音速で移動していることになります🚀🌍 このシミュレーションは、マッハ1、つまり時速約1,330kmで日本を超音速鉄道で旅するとどのような感じになるかを視覚化したものです。現在、日本の最速列車は約時速320kmで運行されており..."""

caption_box = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable((
        By.XPATH,
        "//div[@role='textbox' and @contenteditable='true']"
    ))
)

caption_box.click()
time.sleep(0.5)

# vider le champ au cas où
caption_box.send_keys(Keys.CONTROL, "a")
caption_box.send_keys(Keys.BACKSPACE)

# copier puis coller
pyperclip.copy(caption_text)
caption_box.send_keys(Keys.CONTROL, "v")

share_button = WebDriverWait(driver, 15).until(
    EC.element_to_be_clickable((
        By.XPATH,
        "//div[@role='button' and (text()='Partager' or text()='Share')]"
    ))
)
share_button.click()

input("Appuie sur Entrée pour fermer...")
driver.quit()