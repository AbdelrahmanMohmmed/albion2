import tkinter as tk
from threading import Thread
from ultralytics import YOLO
import mss
import pyautogui
import numpy as np
import cv2
import random
import time
import keyboard  # pip install keyboard

# -----------------------------
# CONFIG
# -----------------------------
MODEL_PATH = "best.pt"
CONF = 0.5
INITIAL_SLEEP = 1.0  # seconds between actions
SLEEP_INCREMENT = 0.5  # increment sleep for realism
SCREEN_WIDTH, SCREEN_HEIGHT = pyautogui.size()
monitor = {"top": 0, "left": 0, "width": SCREEN_WIDTH, "height": SCREEN_HEIGHT}

RESOURCE_CLASSES = [6, 7, 8, 9]  # example: ores only
direction = "bottom"  # default back direction
running = False

# -----------------------------
# LOAD MODEL
# -----------------------------
model = YOLO(MODEL_PATH)

# -----------------------------
# UTILS
# -----------------------------
def choose_direction_click():
    """Return a random point along chosen direction for back click"""
    margin = 250  # pixels from edge

    if direction == "top":
        x = random.randint(margin, SCREEN_WIDTH - margin)
        y = random.randint(0, SCREEN_HEIGHT // 4)
    elif direction == "bottom":
        x = random.randint(margin, SCREEN_WIDTH - margin)
        y = random.randint(SCREEN_HEIGHT * 3 // 4, SCREEN_HEIGHT - margin)
    elif direction == "left":
        x = random.randint(0, SCREEN_WIDTH // 4)
        y = random.randint(margin, SCREEN_HEIGHT - margin)
    elif direction == "right":
        x = random.randint(SCREEN_WIDTH * 3 // 4, SCREEN_WIDTH - margin)
        y = random.randint(margin, SCREEN_HEIGHT - margin)
    else:
        x = SCREEN_WIDTH // 2
        y = SCREEN_HEIGHT // 2
    return x, y

def find_closest_resource(boxes):
    """Find closest resource based on screen center"""
    closest = None
    min_dist = 999999
    center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

    for box in boxes:
        cls_id = int(box.cls[0])
        if cls_id not in RESOURCE_CLASSES:
            continue
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2
        dist = ((cx - center[0]) ** 2 + (cy - center[1]) ** 2) ** 0.5
        if dist < min_dist:
            min_dist = dist
            closest = (cx, cy)
    return closest

# -----------------------------
# BOT LOOP
# -----------------------------
def bot_loop():
    global running
    sct = mss.mss()
    sleep_time = INITIAL_SLEEP

    print("Bot loop started")

    while running:
        frame = np.array(sct.grab(monitor))
        frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

        results = model(frame, conf=CONF)
        target_clicked = False

        for r in results:
            if len(r.boxes) > 0:
                target = find_closest_resource(r.boxes)
                if target:
                    # --- Step 1: click resource ---
                    pyautogui.moveTo(target[0], target[1], duration=0.2)
                    pyautogui.click()
                    print(f"Clicked resource at {target}")
                    time.sleep(sleep_time)

                    # --- Step 2: directional "back" click ---
                    bx, by = choose_direction_click()
                    pyautogui.moveTo(bx, by, duration=0.2)
                    pyautogui.click()
                    print(f"Clicked back at {bx},{by} ({direction})")
                    time.sleep(sleep_time + 0.5)  # longer sleep

                    # --- Step 3: click resource again ---
                    pyautogui.moveTo(target[0], target[1], duration=0.2)
                    pyautogui.click()
                    print(f"Clicked resource again at {target}")
                    time.sleep(sleep_time + 1.0)  # longer sleep

                    # increase sleep for realism
                    sleep_time += SLEEP_INCREMENT

                    target_clicked = True
                    break  # only one resource per loop


        # check F9 hotkey to stop
        if keyboard.is_pressed("F9"):
            running = False
            print("Bot stopped by F9")
            break

# -----------------------------
# GUI
# -----------------------------
def start_bot_gui():
    global running
    if not running:
        running = True
        t = Thread(target=bot_loop)
        t.start()
        print("Bot started via GUI")

def stop_bot_gui():
    global running
    running = False
    print("Bot stopped via GUI")

def set_direction_top():    global direction; direction="top"
def set_direction_bottom(): global direction; direction="bottom"
def set_direction_left():   global direction; direction="left"
def set_direction_right():  global direction; direction="right"

# -----------------------------
# TKINTER SETUP
# -----------------------------
root = tk.Tk()
root.title("Albion CV Bot v5")

tk.Button(root, text="Start Bot (F8)", command=start_bot_gui, width=25).pack(pady=5)
tk.Button(root, text="Stop Bot (F9)", command=stop_bot_gui, width=25).pack(pady=5)

tk.Label(root, text="Directional Back Click").pack(pady=5)
tk.Button(root, text="Top", command=set_direction_top, width=10).pack(pady=2)
tk.Button(root, text="Bottom", command=set_direction_bottom, width=10).pack(pady=2)
tk.Button(root, text="Left", command=set_direction_left, width=10).pack(pady=2)
tk.Button(root, text="Right", command=set_direction_right, width=10).pack(pady=2)

tk.Label(root, text="Hotkeys: F8 Start / F9 Stop").pack(pady=5)

root.mainloop()
