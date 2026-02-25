from pynput import mouse, keyboard
import json,sys

positions = []
print("Click anywhere to record positions.")
print("Press ESC to stop recording and save.")

def on_click(x, y, button, pressed):
    if pressed:
        positions.append((x, y))
        print(f"Recorded: {x}, {y}")

def on_press(key):
    if key == keyboard.Key.esc:
        print("Saving positions...")
        with open("positions.json", "w") as f:
            json.dump(positions, f)
        print("Saved to positions.json")
        sys.exit('saved')
        return False

with mouse.Listener(on_click=on_click) as mouse_listener:
    with keyboard.Listener(on_press=on_press) as keyboard_listener:
        mouse_listener.join()
        keyboard_listener.join()
