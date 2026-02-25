import pyautogui
import json
import time

SLEEP_BETWEEN_CLICKS = 9     # seconds
GATHER_TIME = 9             # seconds after iron click

with open("positions.json", "r") as f:
    positions = json.load(f)

print("Starting in 3 seconds...")
time.sleep(3)

while True:
    for i, (x, y) in enumerate(positions):
        print(f"Clicking {x}, {y}")
        pyautogui.click(x, y)

        # long sleep every second click (resource)
        if i % 2 == 0:
            time.sleep(GATHER_TIME)
        else:
            time.sleep(SLEEP_BETWEEN_CLICKS)
