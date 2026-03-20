from pynput import mouse

def on_click(x, y, button, pressed):
    # On affiche seulement au moment du clic (pas au relâchement)
    if pressed and button == mouse.Button.right:
        print(f"Clic droit détecté aux coordonnées : ({x}, {y})")

# Listener (écoute en continu)
with mouse.Listener(on_click=on_click) as listener:
    print("En attente de clic droit... (Ctrl + C pour arrêter)")
    listener.join()