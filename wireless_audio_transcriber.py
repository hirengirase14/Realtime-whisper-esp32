import sounddevice as sd
import numpy as np
import socket
import queue
import threading
import sys
import time
from whisper import load_model

# ========== CONFIG ==========
ESP32_IP = "192.168.137.163"  # Your ESP32's IP address
ESP32_PORT = 8080
MODEL_NAME = "tiny"
SAMPLERATE = 16000
DEVICE = None
CHUNK_SECONDS = 3.0
# ============================

# Global socket variable
sock = None

def connect_to_esp32():
    """Connect to ESP32 over WiFi"""
    global sock
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5.0)
        sock.connect((ESP32_IP, ESP32_PORT))
        print(f"✅ Connected to ESP32 at {ESP32_IP}:{ESP32_PORT}")
        return sock
    except Exception as e:
        print(f"❌ Failed to connect to ESP32: {e}")
        sock = None
        return None

print("Loading Whisper model:", MODEL_NAME)
model = load_model(MODEL_NAME, device="cpu")
print("✅ Model loaded")

# Audio queue for streaming
q = queue.Queue()
sock = connect_to_esp32()

def audio_callback(indata, frames, time_info, status):
    """Callback for audio input"""
    if status:
        print("Audio status:", status, file=sys.stderr)
    # Convert to mono and enqueue
    arr = indata
    if arr.ndim > 1:
        arr = np.mean(arr, axis=1)
    q.put(arr.copy())

def transcriber_thread():
    """Thread that processes audio and sends to ESP32"""
    global sock
    buffer = np.empty((0,), dtype=np.float32)
    samples_per_chunk = int(CHUNK_SECONDS * SAMPLERATE)

    while True:
        try:
            chunk = q.get(timeout=1.0)
        except queue.Empty:
            continue

        buffer = np.concatenate([buffer, chunk], axis=0)

        # Process when we have enough audio
        while len(buffer) >= samples_per_chunk:
            piece = buffer[:samples_per_chunk]
            buffer = buffer[samples_per_chunk:]

            try:
                piece = piece.astype(np.float32)
                result = model.transcribe(piece, fp16=False)
                text = result.get("text", "").strip()

                if text and len(text) > 3:  # Filter out very short results
                    print(f"\n🎤 You said: {text}")
                    
                    if sock:
                        try:
                            # Send transcribed text to ESP32 wirelessly
                            sock.send((text + "\n").encode("utf-8", errors="replace"))
                            print(f"📡 Sent to ESP32 wirelessly!")
                            
                        except Exception as e:
                            print(f"❌ Wireless send error: {e}")
                            # Try to reconnect
                            sock = connect_to_esp32()
                else:
                    print(".", end="", flush=True)  # Show listening indicator
                    
            except Exception as e:
                print(f"❌ Transcription error: {e}")

def reconnect_thread():
    """Background thread to handle reconnections"""
    global sock
    while True:
        time.sleep(5)
        if sock is None:
            print("🔄 Attempting to reconnect to ESP32...")
            sock = connect_to_esp32()

if __name__ == "__main__":
    # Start transcriber thread
    t1 = threading.Thread(target=transcriber_thread, daemon=True)
    t1.start()
    
    # Start reconnection thread
    t2 = threading.Thread(target=reconnect_thread, daemon=True)
    t2.start()

    try:
        with sd.InputStream(channels=1, callback=audio_callback, 
                          samplerate=SAMPLERATE, device=DEVICE, blocksize=0):
            print("\n" + "="*50)
            print("🎤 WIRELESS AUDIO TRANSCRIPTION ACTIVE")
            print("="*50)
            print("Speak into your microphone...")
            print("Transcribed text will be sent wirelessly to ESP32")
            print("Press CTRL + C to stop")
            print("="*50)
            
            while True:
                time.sleep(0.1)
                
    except KeyboardInterrupt:
        print("\n🛑 Stopping transcription...")
    except Exception as e:
        print(f"❌ Audio input error: {e}")
    finally:
        if sock:
            sock.close()
        print("Connection closed")
        sys.exit(0)