import tkinter as tk
from pynput import mouse, keyboard
import json
import threading

positions = []
recording = False
paused = False

mouse_listener = None
keyboard_listener = None

def log(msg):
    status_label.config(text=msg)
    print(msg)

def on_click(x, y, button, pressed):
    global positions, recording, paused
    if recording and not paused and pressed:
        positions.append((x, y))
        log(f"Recorded: {x}, {y}")

def on_key_press(key):
    global paused, recording

    try:
        if key == keyboard.Key.f8:
            paused = not paused
            if paused:
                log("Paused recording (F8)")
            else:
                log("Resumed recording (F8)")

        if key == keyboard.Key.f9:
            stop_recording()
            return False
    except:
        pass


def start_recording():
    global recording, paused, positions, mouse_listener, keyboard_listener

    if recording:
        return

    positions = []
    recording = True
    paused = False
    log("Recording started... Click to record positions (F8 pause, F9 stop)")

    mouse_listener = mouse.Listener(on_click=on_click)
    keyboard_listener = keyboard.Listener(on_press=on_key_press)

    mouse_listener.start()
    keyboard_listener.start()


def stop_recording():
    global recording, mouse_listener, keyboard_listener

    if not recording:
        return

    recording = False

    if mouse_listener:
        mouse_listener.stop()
    if keyboard_listener:
        keyboard_listener.stop()

    with open("positions.json", "w") as f:
        json.dump(positions, f)

    log(f"Stopped. Saved {len(positions)} positions to positions.json")


def toggle_pause():
    global paused
    if not recording:
        return

    paused = not paused
    if paused:
        log("Paused recording")
    else:
        log("Resumed recording")


# ---------------- GUI ----------------

root = tk.Tk()
root.title("Positioning Recorder")
root.geometry("400x250")

title = tk.Label(root, text="Positioning Recorder", font=("Arial", 16))
title.pack(pady=10)

status_label = tk.Label(root, text="Idle", fg="blue")
status_label.pack(pady=5)

start_btn = tk.Button(root, text="Start Recording", width=20, command=start_recording)
start_btn.pack(pady=5)

pause_btn = tk.Button(root, text="Pause / Resume (F8)", width=20, command=toggle_pause)
pause_btn.pack(pady=5)

stop_btn = tk.Button(root, text="Stop & Save (F9)", width=20, command=stop_recording)
stop_btn.pack(pady=5)

info = tk.Label(
    root,
    text="Hotkeys:\nF8 = Pause/Resume\nF9 = Stop & Save",
    fg="gray"
)
info.pack(pady=10)

root.mainloop()
