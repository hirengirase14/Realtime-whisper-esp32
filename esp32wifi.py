import socket
import time

def connect_to_esp32():
    ESP32_HOST = "esp32.local"
    PORT = 8080
    
    print(f"Connecting to {ESP32_HOST}:{PORT}")
    
    try:
        # Create socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        
        # Get IP from hostname
        esp32_ip = socket.gethostbyname(ESP32_HOST)
        print(f"Resolved {ESP32_HOST} -> {esp32_ip}")
        
        sock.connect((esp32_ip, PORT))
        print("✅ Connected to ESP32!")
        
        # Test communication
        message = "Hello from Python over WiFi!"
        print(f"Sending: {message}")
        sock.send((message + "\n").encode())
        
        response = sock.recv(1024).decode().strip()
        print(f"ESP32: {response}")
        
        # Chat loop
        while True:
            user_input = input("Enter message (or 'quit'): ")
            if user_input.lower() == 'quit':
                break
            sock.send((user_input + "\n").encode())
            response = sock.recv(1024).decode().strip()
            print(f"ESP32: {response}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        try:
            sock.close()
            print("Connection closed")
        except:
            pass

if __name__ == "__main__":
    connect_to_esp32()