import pyautogui
import time
import sys

time.sleep(5)

# Déplacer la souris à une position (x, y)
# pyautogui.moveTo(1306, 179)
# pyautogui.click()
# pyautogui.hotkey('ctrl', 'num0')

for i in range(20):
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
    
    time.sleep(10)
    pyautogui.moveTo(1257, 397)
    pyautogui.click()
    time.sleep(1)
    pyautogui.moveTo(1363, 398)
    pyautogui.click()
    
    time.sleep(5)
    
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