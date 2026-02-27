import sounddevice as sd
import numpy as np
import serial
import queue
import threading
import sys
import time
from whisper import load_model

# ========== CONFIG ==========
SERIAL_PORT = "COM5"
BAUDRATE = 115200
MODEL_NAME = "base"  # Better accuracy than "tiny"
SAMPLERATE = 16000

# ⚠️ Let's find the correct INMP441 device automatically
DEVICE = None  # We'll detect it automatically
CHUNK_SECONDS = 3.0
# ============================

def find_inmp441_device():
    """Try to find INMP441 in the device list"""
    devices = sd.query_devices()
    
    # Common INMP441 names (try different patterns)
    inmp441_patterns = [
        'INMP441', 'I2S', 'USB Audio', 'Microphone Array',
        'External Mic', 'USB Mic', 'Digital Mic'
    ]
    
    print("Searching for INMP441 microphone...")
    for i, device in enumerate(devices):
        device_name = device['name'].lower()
        max_input_channels = device['max_input_channels']
        
        print(f"Device {i}: {device['name']} (Inputs: {max_input_channels})")
        
        # Check if this looks like an external microphone
        if max_input_channels > 0:  # Has input capability
            for pattern in inmp441_patterns:
                if pattern.lower() in device_name:
                    print(f"✅ Found potential INMP441 at device {i}: {device['name']}")
                    return i
            
            # Also check if it's not the built-in laptop mic
            if ('realtek' not in device_name and 
                'array' not in device_name and 
                'built-in' not in device_name):
                print(f"⚠️  Possible external mic at device {i}: {device['name']}")
                return i
    
    print("❌ INMP441 not found. Using default input device.")
    return sd.default.device[0]

def improve_audio_quality(audio_data):
    """Simple audio processing without scipy"""
    try:
        # Normalize audio to prevent clipping
        max_val = np.max(np.abs(audio_data))
        if max_val > 0:
            audio_data = audio_data / max_val * 0.9  # Leave some headroom
        
        # Simple high-pass filter (remove low-frequency noise)
        # This is a basic DC removal filter
        alpha = 0.95
        filtered = np.zeros_like(audio_data)
        filtered[0] = audio_data[0]
        for i in range(1, len(audio_data)):
            filtered[i] = alpha * (filtered[i-1] + audio_data[i] - audio_data[i-1])
        
        return filtered
        
    except Exception as e:
        print(f"Audio processing error: {e}")
        return audio_data

# ---- Prepare serial ----
try:
    ser = serial.Serial(SERIAL_PORT, BAUDRATE, timeout=1)
    time.sleep(1.0)
    print(f"[serial] Opened {SERIAL_PORT} @ {BAUDRATE}")
except Exception as e:
    print(f"[serial] Could not open {SERIAL_PORT}: {e}")
    ser = None

print("Loading Whisper model:", MODEL_NAME)
model = load_model(MODEL_NAME, device="cpu")
print("Model loaded.")

# Find INMP441 device
DEVICE = find_inmp441_device()
print(f"Using audio device: {DEVICE} - {sd.query_devices(DEVICE)['name']}")

# Test audio input
print("Testing audio input...")
try:
    test_duration = 2.0
    test_audio = sd.rec(int(test_duration * SAMPLERATE), 
                       samplerate=SAMPLERATE, 
                       channels=1, 
                       device=DEVICE)
    sd.wait()
    print(f"✅ Audio test successful - Recorded {len(test_audio)} samples")
except Exception as e:
    print(f"❌ Audio test failed: {e}")

# ---- Audio queue for streaming ----
q = queue.Queue()

def audio_callback(indata, frames, time_info, status):
    if status:
        print("Audio status:", status, file=sys.stderr)
    
    # Convert to mono
    arr = indata
    if arr.ndim > 1:
        arr = np.mean(arr, axis=1)
    
    # Apply audio processing
    arr = improve_audio_quality(arr)
    
    q.put(arr.copy())

def transcriber_thread():
    buffer = np.empty((0,), dtype=np.float32)
    samples_per_chunk = int(CHUNK_SECONDS * SAMPLERATE)

    while True:
        try:
            chunk = q.get(timeout=1.0)
        except queue.Empty:
            continue

        buffer = np.concatenate([buffer, chunk], axis=0)

        while len(buffer) >= samples_per_chunk:
            piece = buffer[:samples_per_chunk]
            buffer = buffer[samples_per_chunk:]

            try:
                piece = piece.astype(np.float32)
                
                # Better transcription with optimized parameters
                result = model.transcribe(
                    piece, 
                    fp16=False,
                    language='en',  # Specify English for better accuracy
                    temperature=0.0,  # More deterministic
                    no_speech_threshold=0.6,  # Better silence handling
                    logprob_threshold=-1.0,
                    compression_ratio_threshold=2.4
                )
                
                text = result.get("text", "").strip()

                # Filter out poor quality transcriptions
                if (text and len(text) > 3 and 
                    not text.startswith('Thank you for watching') and
                    not text.startswith('Thank you')):
                    
                    print(f"🎤 You said: {text}")
                    
                    if ser and ser.is_open:
                        try:
                            # Clean and shorten text for LCD
                            clean_text = ' '.join(text.split())
                            if len(clean_text) > 32:
                                clean_text = clean_text[:32]  # Limit for LCD
                            
                            ser.write((clean_text + "\n").encode("utf-8", errors="replace"))
                            ser.flush()
                            print(f"📡 Sent to ESP32: {clean_text}")
                        except Exception as e:
                            print("[serial] Write error:", e)
                else:
                    if text:
                        print(f"Filtered out: '{text}'")
                    # else:
                    #     print("No speech detected")
                    
            except Exception as e:
                print("Transcription error:", e)

if __name__ == "__main__":
    t = threading.Thread(target=transcriber_thread, daemon=True)
    t.start()

    try:
        with sd.InputStream(
            channels=1, 
            callback=audio_callback, 
            samplerate=SAMPLERATE, 
            device=DEVICE, 
            blocksize=int(SAMPLERATE * 0.1),
            dtype=np.float32
        ):
            print("\n" + "="*50)
            print("🎤 SPEECH-TO-TEXT ACTIVE")
            print("="*50)
            print("Speak clearly into the INMP441 microphone")
            print("Transcribed text will appear on ESP32 LCD")
            print("Press CTRL + C to stop")
            print("="*50)
            
            while True:
                time.sleep(0.1)
                
    except KeyboardInterrupt:
        print("\n🛑 Stopping...")
    except Exception as e:
        print(f"❌ Audio input error: {e}")
    finally:
        if ser:
            ser.close()
        sys.exit(0)