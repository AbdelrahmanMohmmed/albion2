import cv2
import numpy as np
import mss
import time
import pyautogui
import random
import sounddevice as sd
import keyboard
import threading

# ---------------- CONFIG ---------------- #

CAST_POSITION = (760, 740)

# region where YOUR splash appears (adjust this!)
BOBBER_REGION = {"top": 800, "left": 800, "width": 200, "height": 200}

MOTION_THRESHOLD = 4000     # pixels changed
SOUND_THRESHOLD = 0.05      # volume spike
IGNORE_AFTER_CAST = 2.0     # seconds
COOLDOWN = 3.0              # seconds between detections

STOP_KEY = "esc"

# -------------------------------------- #

last_sound_time = 0
last_trigger_time = 0
running = True


def stop_bot():
    print("\n[STOP] Bot stopped")
    exit()


# ---------- SOUND DETECTION THREAD ---------- #

def sound_listener():
    global last_sound_time

    def callback(indata, frames, time_info, status):
        global last_sound_time
        volume = np.linalg.norm(indata)
        if volume > SOUND_THRESHOLD:
            last_sound_time = time.time()

    with sd.InputStream(callback=callback):
        while True:
            time.sleep(0.01)


# ---------- MOTION DETECTION ---------- #

def motion_detected(prev_frame, current_frame):
    diff = cv2.absdiff(prev_frame, current_frame)
    thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)[1]
    motion = cv2.countNonZero(thresh)
    return motion > MOTION_THRESHOLD


# ---------- MAIN BOT ---------- #

def start_fishing():
    print("[ACTION] Casting line...")
    pyautogui.moveTo(CAST_POSITION, duration=0.2)
    pyautogui.click()
    time.sleep(IGNORE_AFTER_CAST)


def wait_for_fish():
    global last_trigger_time

    print("[STATE] Waiting for fish (motion + sound)...")

    sct = mss.mss()
    prev_gray = None

    while True:
        if keyboard.is_pressed(STOP_KEY):
            stop_bot()

        now = time.time()

        img = np.array(sct.grab(BOBBER_REGION))
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        if prev_gray is None:
            prev_gray = gray
            continue

        motion = motion_detected(prev_gray, gray)
        sound_recent = (now - last_sound_time) < 0.5

        # require BOTH motion + sound
        if motion and sound_recent and (now - last_trigger_time) > COOLDOWN:
            print("[EVENT] Fish bite detected (motion + sound)")
            last_trigger_time = now
            pyautogui.click()
            time.sleep(0.5)
            return

        prev_gray = gray
        time.sleep(0.2)


def catch_fish():
    print("[STATE] Catching fish...")
    start_time = time.time()

    while True:
        if keyboard.is_pressed(STOP_KEY):
            stop_bot()

        pyautogui.click()
        time.sleep(random.uniform(0.15, 0.3))

        # stop after some time (minigame length safety)
        if time.time() - start_time > 6:
            print("[EVENT] Catch phase finished")
            return


def main():
    print("Starting bot in 5 seconds...")
    print("Press ESC to stop.")
    time.sleep(5)

    # start sound listener thread
    threading.Thread(target=sound_listener, daemon=True).start()

    while True:
        start_fishing()
        wait_for_fish()
        catch_fish()
        time.sleep(1)


if __name__ == "__main__":
    main()
