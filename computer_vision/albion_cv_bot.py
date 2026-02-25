from ultralytics import YOLO
import cv2
import numpy as np
import mss
import pyautogui
import math
import time

model = YOLO("best.pt")

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 1024
CENTER = (SCREEN_WIDTH//2, SCREEN_HEIGHT//2)

sct = mss.mss()

monitor = {"top": 0, "left": 0, "width": SCREEN_WIDTH, "height": SCREEN_HEIGHT}

CONF = 0.5
CLICK_DELAY = 4.5

def find_closest(boxes):
    closest = None
    min_dist = 999999

    for box in boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        cx = (x1 + x2)//2
        cy = (y1 + y2)//2

        dist = math.dist((cx, cy), CENTER)

        if dist < min_dist:
            min_dist = dist
            closest = (cx, cy)

    return closest

while True:
    frame = np.array(sct.grab(monitor))
    frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

    results = model(frame, conf=CONF)

    for r in results:
        if len(r.boxes) > 0:
            target = find_closest(r.boxes)

            if target:
                pyautogui.moveTo(target[0], target[1], duration=0.2)
                pyautogui.click()
                time.sleep(CLICK_DELAY)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
