import pyautogui
import time
import random
import keyboard  # pip install keyboard

# ---------------- CONFIG ---------------- #

CAST_POSITION = (760, 740)

CONFIDENCE = 0.8          # normal confidence
FOUND_CONFIDENCE = 0.76   # lower only for found detection

WAIT_TIMEOUT = 70  # seconds to wait for fish before recasting

IMAGES = {
    "idle": "photos/idle.png",
    "fishing": "photos/fishing.png",
    "catching": "photos/catching.png",

    # multiple found images
    "found": [
        "photos/found2.png",
        "photos/found3.png",
    ]
}

STOP_KEY = "esc"

# ---------------------------------------- #


def image_exists(name):
    try:
        # Special handling for found (multiple images + lower confidence)
        if name == "found":
            for img in IMAGES["found"]:
                try:
                    loc = pyautogui.locateOnScreen(
                        img,
                        confidence=FOUND_CONFIDENCE,
                        grayscale=True
                    )
                    if loc:
                        print(f"[DETECTED] found -> {img}")
                        return True
                except pyautogui.ImageNotFoundException:
                    continue
            return False

        # Normal images
        else:
            loc = pyautogui.locateOnScreen(
                IMAGES[name],
                confidence=CONFIDENCE,
                grayscale=True
            )
            if loc:
                print(f"[DETECTED] {name}")
                return True
            return False

    except pyautogui.ImageNotFoundException:
        return False


def start_fishing():
    print("[ACTION] Casting line...")
    pyautogui.moveTo(CAST_POSITION, duration=0.2)
    pyautogui.click()
    time.sleep(3)


def wait_for_fish():
    print("[STATE] Waiting for fish...")
    start_time = time.time()

    while True:
        if keyboard.is_pressed(STOP_KEY):
            stop_bot()

        if image_exists("found"):
            print("[EVENT] Fish found!")
            pyautogui.click()
            time.sleep(0.8)  # let catching UI appear
            return True

        if time.time() - start_time > WAIT_TIMEOUT:
            print("[TIMEOUT] No fish, recasting...")
            return False

        time.sleep(0.5)


def catch_fish():
    print("[STATE] Catching fish...")

    # wait until catching UI appears
    start_time = time.time()
    while not image_exists("catching"):
        if keyboard.is_pressed(STOP_KEY):
            stop_bot()

        if time.time() - start_time > 5:
            print("[ERROR] Catch UI never appeared")
            return

        time.sleep(0.2)

    print("[EVENT] Catch UI detected")

    while True:
        if keyboard.is_pressed(STOP_KEY):
            stop_bot()

        if image_exists("catching"):
            pyautogui.click()
            time.sleep(random.uniform(0.15, 0.3))
        else:
            print("[EVENT] Catch finished")
            return


def stop_bot():
    print("\n[STOP] Bot stopped by user")
    exit()


def main():
    print("Starting bot in 5 seconds...")
    print("Press ESC anytime to stop.")
    time.sleep(5)

    while True:
        start_fishing()

        success = wait_for_fish()
        if not success:
            continue

        catch_fish()
        time.sleep(1)


if __name__ == "__main__":
    main()
