import tkinter as tk
import threading
import albion_cv_bot

running = False

def start_bot():
    global running
    running = True
    threading.Thread(target=albion_cv_bot.main).start()

def stop_bot():
    global running
    running = False

root = tk.Tk()
root.title("Albion CV Bot")

btn_start = tk.Button(root, text="Start Bot", command=start_bot)
btn_stop = tk.Button(root, text="Stop Bot", command=stop_bot)

btn_start.pack(pady=10)
btn_stop.pack(pady=10)

root.mainloop()
