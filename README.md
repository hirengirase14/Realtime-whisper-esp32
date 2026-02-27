# 🎙️ Speech-to-Text Transcription System

A real-time audio transcription system using OpenAI's Whisper model with ESP32 integration for displaying transcriptions on an LCD screen.

##📁 Structure

```
vs speech/
├── realtime_whisper_serial.py      # Main speech-to-text application
├── wireless_audio_transcriber.py   # Alternative wireless implementation
├── esp32wifi.py                    # ESP32 WiFi communication
├── test_connection.py              # Serial connection testing utility
├── micro_speech_test.h             # Micro speech model (TensorFlow Lite)
├── sketch_oct30a_/                 # Arduino sketches
│   ├── sketch_oct30a_.ino          # Main ESP32 sketch
│   ├── micro_speech_model.h        # TensorFlow Lite model
│   └── tensotflow.h                # TensorFlow Lite headers
├── transmitor.ino/                 # Transmitter code
│   └── transmitor.ino.ino
└── wireless/                       # Wireless communication
    └── wireless.ino
```

##🚀 Quick Start

### Prerequisites
- Python 3.8+
- ESP32 development board
- INMP441 I2S microphone
- 16x2 LCD display (optional)
- USB cable for serial communication

### Installation

1. **Install Python dependencies:**
```bash
pip install sounddevice numpy pyserial openai-whisper
```

2. **Upload ESP32 sketch:**
- Open `sketch_oct30a_/sketch_oct30a_.ino` in Arduino IDE
- Install required libraries:
  - `LiquidCrystal_I2C` (for LCD display)
  - `WiFi` (for wireless connectivity)
- Upload to ESP32

3. **Configure serial port:**
```python
# In realtime_whisper_serial.py
SERIAL_PORT = "COM5"  # Change to your ESP32 port
BAUDRATE = 115200
```

### Usage

**Start the transcription system:**
```bash
python realtime_whisper_serial.py
```

**Test serial connection:**
```bash
python test_connection.py
```

##🎯 Features

### Real-time Transcription
- Continuous audio capture from INMP441 microphone
- Real-time processing with Whisper model
- Configurable chunk size (default: 3 seconds)
- Automatic device detection

### Audio Processing
- Automatic microphone detection
- Audio normalization to prevent clipping
- Basic high-pass filtering for noise reduction
- Mono conversion for Whisper compatibility

### ESP32 Integration
- Serial communication at 115200 baud
- LCD display support (16x2 character display)
- Automatic text formatting for display constraints
- WiFi connectivity options

### Model Configuration
```python
MODEL_NAME = "base"        # Options: tiny, base, small, medium, large
SAMPLERATE = 16000         # Audio sample rate (Hz)
CHUNK_SECONDS = 3.0        # Audio chunk duration (seconds)
```

##⚙ Configuration

### Audio Settings
```python
# Microphone device detection
inmp441_patterns = [
    'INMP441', 'I2S', 'USB Audio', 'Microphone Array',
    'External Mic', 'USB Mic', 'Digital Mic'
]
```

### Whisper Parameters
```python
result = model.transcribe(
    audio_chunk,
    fp16=False,                    # CPU compatibility
    language='en',                  # Language specification
    temperature=0.0,               # Deterministic output
    no_speech_threshold=0.6,      # Silence detection
    logprob_threshold=-1.0,        # Quality filtering
    compression_ratio_threshold=2.4 # Repetition filtering
)
```

### Serial Communication
```python
SERIAL_PORT = "COM5"      # Adjust for your system
BAUDRATE = 115200         # Match ESP32 sketch settings
```

##🔧 Troubleshooting

### Common Issues

**1. Microphone not detected:**
```bash
# List available audio devices
python -c "import sounddevice as sd; print(sd.query_devices())"
```

**2. Serial connection failed:**
- Check COM port in Device Manager
- Ensure ESP32 is properly connected
- Verify baud rate matches sketch settings

**3. Poor transcription quality:**
- Speak clearly and at consistent volume
- Reduce background noise
- Try different Whisper model sizes
- Adjust `no_speech_threshold` parameter

**4. Audio clipping/distortion:**
- Move microphone closer to sound source
- Adjust `improve_audio_quality()` parameters
- Check microphone sensitivity settings

### Debug Mode
Enable verbose logging by adding:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📊 Performance Tips

### Model Selection
- **tiny**: Fastest, lowest accuracy (~32x real-time)
- **base**: Good balance (~16x real-time)⭐ *Recommended*
- **small**: Better accuracy, slower (~6x real-time)
- **medium**: High accuracy, resource intensive (~2x real-time)
- **large**: Best accuracy, slowest (~1x real-time)

### Optimization
```python
# For CPU-only systems
model = whisper.load_model("base", device="cpu")

# For systems with CUDA
model = whisper.load_model("small", device="cuda")
```

### Memory Management
- Monitor buffer size to prevent memory overflow
- Adjust `CHUNK_SECONDS` based on system performance
- Consider using `temperature_increment_on_fallback` for reliability

##🛠️ Development

### Adding New Features

**Custom audio processing:**
```python
def custom_audio_filter(audio_data):
    # Add your processing logic here
    return processed_audio
```

**Alternative transcription services:**
- Google Speech-to-Text API
- Azure Speech Services
- Amazon Transcribe

### Testing
```bash
# Run connection tests
python test_connection.py

# Test audio input
python -c "
import sounddevice as sd
import numpy as np
print('Recording test...')
audio = sd.rec(int(3 * 16000), samplerate=16000, channels=1)
sd.wait()
print(f'Recorded {len(audio)} samples')
"
```

## 📱 Wireless Implementation

The project includes wireless alternatives:

1. **`wireless_audio_transcriber.py`** - WiFi-based transcription
2. **`transmitor.ino/transmitor.ino.ino`** - ESP32 transmitter code
3. **`wireless/wireless.ino`** - Wireless communication protocol

##🤝 Contributing

### Hardware Requirements
- ESP32 development board (e.g., ESP32-DevKitC)
- INMP441 I2S digital microphone
- 16x2 LCD display (I2C interface)
- Breadboard and jumper wires
- 3.3V power supply

### Software Dependencies
```txt
sounddevice>=0.4.4
numpy>=1.21.0
pyserial>=3.5
openai-whisper>=20231117
```

## 📄 License

This project is for educational and personal use. OpenAI Whisper is licensed under MIT License.

##🆘 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Verify all hardware connections
3. Ensure dependencies are properly installed
4. Test components individually (microphone, ESP32, serial connection)

## 📈 Future Enhancements

- [ ] Multi-language support
- [ ] Voice activity detection (VAD)
- [ ] Custom wake word detection
- [ ] Cloud-based transcription options
- [ ] Mobile app integration
- [ ] Real-time translation capabilities

---

*Built with ❤️ using OpenAI Whisper and ESP32*