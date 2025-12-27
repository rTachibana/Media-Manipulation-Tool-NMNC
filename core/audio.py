import threading
import time
import numpy as np

# --- PATCH START ---
# Fix for soundcard compatibility with newer numpy versions
# Redirects binary fromstring calls to frombuffer
_orig_fromstring = np.fromstring
def _patched_fromstring(string, dtype=float, count=-1, sep=''):
    if sep == '':
        return np.frombuffer(string, dtype=dtype, count=count)
    return _orig_fromstring(string, dtype=dtype, count=count, sep=sep)
np.fromstring = _patched_fromstring
# --- PATCH END ---

import soundcard as sc

class AudioAnalyzer:
    def __init__(self, sample_rate=44100, buffer_size=1024):
        self.sample_rate = sample_rate
        self.buffer_size = buffer_size
        self.running = False
        self.thread = None
        self.lock = threading.Lock()
        
        # Frequency bands (normalized 0.0 - 1.0)
        self.spectrum_data = np.zeros(64) # 64 bars
        
        # Find loopback device
        self.mic = self._get_loopback_mic()

    def _get_loopback_mic(self):
        try:
            # On Windows/WASAPI, soundcard supports loopback=True
            return sc.get_microphone(id=str(sc.default_speaker().name), include_loopback=True)
        except Exception as e:
            print(f"Error finding loopback device: {e}")
            # Fallback to default mic if loopback fails (better than crash)
            return sc.default_microphone()

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=1.0)

    def _loop(self):
        if not self.mic:
            return

        try:
            with self.mic.recorder(samplerate=self.sample_rate) as recorder:
                while self.running:
                    # Record a chunk
                    data = recorder.record(numframes=self.buffer_size)
                    # data is (numframes, channels)
                    
                    # Convert to mono
                    mono = np.mean(data, axis=1)
                    
                    # Apply window function to reduce spectral leakage
                    windowed = mono * np.hanning(len(mono))
                    
                    # FFT
                    fft = np.fft.rfft(windowed)
                    magnitude = np.abs(fft)
                    
                    # Normalize and binning
                    # We want ~64 bars. len(magnitude) is buffer_size/2 + 1 ~ 513
                    # We focus on 0-20kHz.
                    # Simple downsampling
                    n_bins = 64
                    step = len(magnitude) // n_bins
                    binned = [np.mean(magnitude[i*step:(i+1)*step]) for i in range(n_bins)]
                    
                    # Scaling (log scale often looks better, or simple amplification)
                    binned = np.array(binned) * 100 # Gain
                    binned = np.clip(binned, 0, 1.0) # Clip to 0-1
                    
                    with self.lock:
                        self.spectrum_data = binned
                        
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"Audio loop error: {e}")
            self.running = False

    def get_spectrum(self):
        with self.lock:
            return self.spectrum_data.copy()

audio_analyzer = AudioAnalyzer()
