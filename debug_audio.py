import soundcard as sc
import numpy as np
import time

print("--- Audio Diagnostic ---")

print("\n[Speakers]")
try:
    speakers = sc.all_speakers()
    for s in speakers:
        print(f" - {s.name} (ID: {s.id})")
    default_speaker = sc.default_speaker()
    print(f"Default Speaker: {default_speaker.name}")
except Exception as e:
    print(f"Error listing speakers: {e}")

print("\n[Microphones / Inputs]")
try:
    mics = sc.all_microphones(include_loopback=True)
    for m in mics:
        print(f" - {m.name} (ID: {m.id}, Loopback: {m.isloopback})")
except Exception as e:
    print(f"Error listing microphones: {e}")

print("\n[Testing Loopback Capture]")
try:
    # Try the logic used in the app
    spk = sc.default_speaker()
    print(f"Targeting loopback for: {spk.name}")
    
    # Method 1: Get by ID
    try:
        mic = sc.get_microphone(id=str(spk.name), include_loopback=True)
        print(f"Found mic by name match: {mic.name}")
    except:
        print("Could not find mic by name match. Searching manually...")
        mic = None
        # Method 2: Search manually
        all_mics = sc.all_microphones(include_loopback=True)
        for m in all_mics:
             # Look for a loopback device that matches default speaker
             if m.isloopback and (spk.name in m.name or "Loopback" in m.name):
                 mic = m
                 print(f"Found loopback candidate: {m.name}")
                 break
    
    if mic:
        print(f"Recording from: {mic.name}")
        print("Please play some audio now...")
        with mic.recorder(samplerate=44100) as recorder:
            for i in range(5):
                data = recorder.record(numframes=44100//5) # 0.2 sec
                vol = np.linalg.norm(data) / np.sqrt(len(data))
                print(f"RMS Volume: {vol:.4f}")
    else:
        print("No suitable loopback device found.")

except Exception as e:
    print(f"Capture test failed: {e}")
    import traceback
    traceback.print_exc()
