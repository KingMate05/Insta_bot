import pyautogui
import time
import sys

time.sleep(5)

REP = 20

def wait_for_image(path, timeout=10, confidence=0.6):
    start = time.time()

    while True:
        try:
            pos = pyautogui.locateCenterOnScreen(path, confidence=confidence)
            if pos:
                return pos
        except:
            pass

        if time.time() - start > timeout:
            return None

        time.sleep(0.5)

for i in range(REP):
    position = pyautogui.locateOnScreen(
        r"F:\User\PROJET\INSTA_BOT\pytaugui\trois_petits_point.jpg",
        confidence=0.8
    )
    
    if position:
        pyautogui.click(position)
    else:
        print("Introuvable")
        sys.exit()    
        
    time.sleep(1)
    
    pyautogui.moveTo(951, 473)
    pyautogui.click()

    time.sleep(1)
    if i == 0:
        pyautogui.hotkey('ctrl', 'n')
    else:
        pyautogui.hotkey('alt', 'tab') 
        pyautogui.hotkey('ctrl', 't')
        
    time.sleep(1)
    pyautogui.hotkey('ctrl', 'l')
    pyautogui.write("s")
    pyautogui.press("enter")
    
    pos = wait_for_image(r"F:\User\PROJET\INSTA_BOT\pytaugui\bouton.jpg")

    time.sleep(1)
        
    pyautogui.moveTo(1257, 397)
    pyautogui.click()
    time.sleep(1)
    pyautogui.moveTo(1363, 398)
    pyautogui.click()
    
    time.sleep(6)
    
    pyautogui.moveTo(948, 718)
    pyautogui.click()
    time.sleep(1)
    pyautogui.moveTo(461, 692)
    pyautogui.click()
    time.sleep(1)
    pyautogui.hotkey('alt', 'tab')
    time.sleep(1)
    pyautogui.press('left')    
    
    time.sleep(10)