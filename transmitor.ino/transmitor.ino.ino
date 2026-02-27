#include <WiFi.h>
#include <WiFiClient.h>
#include <WiFiServer.h>
#include <ESPmDNS.h>
#include <LiquidCrystal_I2C.h>

// WiFi credentials
const char* ssid = "LASTSEEN14";
const char* password = "123456789";

// LCD Setup - CHANGE THE ADDRESS based on scanner results!
// LiquidCrystal_I2C lcd(0x27, 16, 2);  // Most common
// LiquidCrystal_I2C lcd(0x3F, 16, 2);  // Second most common
LiquidCrystal_I2C lcd(0x27, 16, 2);  // ⚠️ CHANGE THIS ADDRESS!

WiFiServer server(8080);
WiFiClient client;

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  // Initialize LCD
  lcd.init();
  lcd.backlight();
  lcd.clear();
  
  Serial.println("=== ESP32 Wireless Speech Display ===");
  
  // Show startup message on LCD
  lcd.setCursor(0, 0);
  lcd.print("Speech Display");
  lcd.setCursor(0, 1);
  lcd.print("Starting...");
  
  // Connect to WiFi
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(1000);
    Serial.print(".");
    attempts++;
    
    // Show progress on LCD
    lcd.setCursor(attempts % 16, 1);
    lcd.print(".");
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n✅ WiFi Connected!");
    Serial.print("📡 IP: ");
    Serial.println(WiFi.localIP());
    
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("WiFi Connected!");
    delay(1000);
    
    // Start mDNS
    if (MDNS.begin("esp32")) {
      Serial.println("✅ mDNS: esp32.local");
    }
    
    // Start TCP server
    server.begin();
    Serial.println("🚀 Server started on port 8080");
    
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("Ready!");
    lcd.setCursor(0, 1);
    lcd.print("Speak now...");
    
  } else {
    Serial.println("\n❌ WiFi Failed");
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("WiFi Failed!");
    lcd.setCursor(0, 1);
    lcd.print("Check hotspot");
  }
}

void displayText(String text) {
  Serial.println("📟 Displaying: " + text);
  
  lcd.clear();
  
  if (text.length() <= 16) {
    // Text fits on one line
    lcd.setCursor(0, 0);
    lcd.print(text);
    lcd.setCursor(0, 1);
    lcd.print("                "); // Clear second line
  } else {
    // Text is longer - split across two lines
    lcd.setCursor(0, 0);
    lcd.print(text.substring(0, 16));
    
    lcd.setCursor(0, 1);
    if (text.length() > 32) {
      lcd.print(text.substring(16, 32) + "...");
    } else {
      lcd.print(text.substring(16));
    }
  }
}

void scrollLongText(String text) {
  // For very long text, scroll horizontally
  if (text.length() <= 32) {
    displayText(text);
    return;
  }
  
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print(text.substring(0, 16));
  lcd.setCursor(0, 1);
  lcd.print(text.substring(16, 32));
  
  delay(2000);
  
  // Scroll if text is longer than 32 characters
  for (int pos = 32; pos < text.length(); pos++) {
    lcd.setCursor(0, 1);
    lcd.print(text.substring(pos - 15, pos + 1));
    delay(300);
  }
}

void loop() {
  // Handle new client connections
  if (server.hasClient()) {
    if (client.connected()) {
      server.available().stop();
    } else {
      client = server.available();
      Serial.println("✅ Python client connected!");
      
      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("Python Connected");
      lcd.setCursor(0, 1);
      lcd.print("Start speaking...");
      delay(2000);
    }
  }
  
  // Handle incoming transcribed text
  if (client && client.connected()) {
    if (client.available()) {
      String transcribedText = client.readStringUntil('\n');
      transcribedText.trim();
      
      if (transcribedText.length() > 0) {
        Serial.println("🎤 Received: " + transcribedText);
        
        // Display on LCD
        if (transcribedText.length() > 32) {
          scrollLongText(transcribedText);
        } else {
          displayText(transcribedText);
        }
        
        // Echo back to Python
        client.println("LCD: " + transcribedText);
      }
    }
  }
  
  delay(100);
}