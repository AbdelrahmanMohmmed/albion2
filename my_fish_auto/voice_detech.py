import sounddevice as sd
import numpy as np

def callback(indata, frames, time, status):
    volume = np.linalg.norm(indata)
    print("Volume:", volume)

print("Make noise (clap, talk, play music)...")

with sd.InputStream(callback=callback):
    input("Press Enter to stop...\n")
