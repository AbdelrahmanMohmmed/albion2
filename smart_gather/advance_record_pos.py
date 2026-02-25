import tkinter as tk
from tkinter import ttk, messagebox
from pynput import mouse, keyboard
import pyautogui
import json
import os
import time
import threading

ROUTES_FOLDER = "routes"
os.makedirs(ROUTES_FOLDER, exist_ok=True)

positions = []
recording = False
paused = False
playing = False

mouse_listener = None
keyboard_listener = None


# ---------------- HOTKEYS ----------------

def on_key_press(key):
    global paused, recording, playing

    if key == keyboard.Key.f8:
        paused = not paused
        status_label.config(text="Paused" if paused else "Running")

    if key == keyboard.Key.f9:
        if recording:
            stop_recording()
        if playing:
            stop_playing()
        return False


# ---------------- RECORDING ----------------

def on_click(x, y, button, pressed):
    global positions, recording, paused
    if recording and not paused and pressed:
        positions.append((x, y))
        status_label.config(text=f"Recorded {len(positions)} points")


def start_recording():
    global recording, paused, positions, mouse_listener, keyboard_listener

    route_name = route_name_entry.get().strip()
    if not route_name:
        messagebox.showerror("Error", "Enter route name first")
        return

    positions = []
    recording = True
    paused = False

    status_label.config(text="Recording... (F8 pause, F9 stop)")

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

    route_name = route_name_entry.get().strip()
    path = os.path.join(ROUTES_FOLDER, f"{route_name}.json")

    with open(path, "w") as f:
        json.dump(positions, f)

    status_label.config(text=f"Saved route: {route_name}")
    refresh_routes()


# ---------------- PLAYING ----------------

def play_route():
    global playing, paused, keyboard_listener

    selected = routes_listbox.get(tk.ACTIVE)
    if not selected:
        messagebox.showerror("Error", "Select a route first")
        return

    path = os.path.join(ROUTES_FOLDER, selected)

    with open(path, "r") as f:
        route = json.load(f)

    delay = float(delay_entry.get())

    playing = True
    paused = False
    status_label.config(text="Playing route... (F8 pause, F9 stop)")

    keyboard_listener = keyboard.Listener(on_press=on_key_press)
    keyboard_listener.start()

    def run():
        global playing
        time.sleep(2)

        while playing:
            for x, y in route:
                if not playing:
                    break
                while paused:
                    time.sleep(0.2)

                pyautogui.click(x, y)
                time.sleep(delay)

    threading.Thread(target=run, daemon=True).start()


def stop_playing():
    global playing, keyboard_listener
    playing = False
    if keyboard_listener:
        keyboard_listener.stop()
    status_label.config(text="Stopped playing")


# ---------------- ROUTES ----------------

def refresh_routes():
    routes_listbox.delete(0, tk.END)
    for file in os.listdir(ROUTES_FOLDER):
        if file.endswith(".json"):
            routes_listbox.insert(tk.END, file)


# ---------------- GUI ----------------

root = tk.Tk()
root.title("Positioning App")
root.geometry("500x400")

tabs = ttk.Notebook(root)
record_tab = ttk.Frame(tabs)
play_tab = ttk.Frame(tabs)

tabs.add(record_tab, text="Record")
tabs.add(play_tab, text="Play")
tabs.pack(expand=1, fill="both")

# ---- Record Tab ----
tk.Label(record_tab, text="Route Name:").pack(pady=5)
route_name_entry = tk.Entry(record_tab)
route_name_entry.pack(pady=5)

tk.Button(record_tab, text="Start Recording", command=start_recording).pack(pady=5)
tk.Button(record_tab, text="Stop & Save", command=stop_recording).pack(pady=5)

# ---- Play Tab ----
routes_listbox = tk.Listbox(play_tab)
routes_listbox.pack(pady=10)

tk.Label(play_tab, text="Delay between clicks (seconds):").pack()
delay_entry = tk.Entry(play_tab)
delay_entry.insert(0, "1")
delay_entry.pack()

tk.Button(play_tab, text="Play Route", command=play_route).pack(pady=5)
tk.Button(play_tab, text="Stop", command=stop_playing).pack(pady=5)

# ---- Status ----
status_label = tk.Label(root, text="Idle", fg="blue")
status_label.pack(pady=10)

tk.Label(root, text="Hotkeys: F8 = Pause/Resume | F9 = Stop", fg="gray").pack()

refresh_routes()
root.mainloop()
