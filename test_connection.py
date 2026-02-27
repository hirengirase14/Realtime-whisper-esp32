import socket
import time

def test_connection():
    ESP32_HOST = "esp32.local"
    PORT = 8080
    
    print("🔍 Testing connection to ESP32...")
    print("Make sure:")
    print("1. ESP32 is powered (power bank)")
    print("2. Laptop is connected to 'LASTSEEN14' hotspot")
    print("3. ESP32 server is running")
    
    try:
        # Try to resolve mDNS
        esp32_ip = socket.gethostbyname(ESP32_HOST)
        print(f"✅ mDNS resolved: {ESP32_HOST} -> {esp32_ip}")
    except:
        print("❌ mDNS failed")
        # Manually set your ESP32's IP address here:
        esp32_ip = "192.168.137.64"  # ⚠️ CHANGE THIS TO YOUR ESP32's IP
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((esp32_ip, PORT))
        print("✅ Connected to ESP32!")
        
        # Test communication
        test_message = "Hello from Python test!"
        print(f"📤 Sending: {test_message}")
        sock.send((test_message + "\n").encode())
        
        response = sock.recv(1024).decode().strip()
        print(f"📨 ESP32 response: {response}")
        
        sock.close()
        print("✅ Connection test PASSED!")
        return True
        
    except Exception as e:
        print(f"❌ Connection test FAILED: {e}")
        return False

if __name__ == "__main__":
    test_connection()