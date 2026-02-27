#include <WiFi.h>
#include <WiFiClient.h>
#include <WiFiServer.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// WiFi credentials
const char* ssid = "LASTSEEN14";
const char* password = "123456789";

// LCD Setup
LiquidCrystal_I2C lcd(0x27, 16, 2);

WiFiServer server(8080);
WiFiClient client;
String receivedText = "";
unsigned long lastUpdate = 0;
const unsigned long CLEAR_AFTER_MS = 8000;

void setup() {
  Serial.begin(115200);
  delay(100);
  
  // Initialize LCD
  Wire.begin(21, 22);
  lcd.init();
  lcd.backlight();
  lcd.clear();
  lcd.setCursor(0,0);
  lcd.print("Connecting...");
  
  Serial.println("=== ESP32 WiFi LCD Display ===");
  
  // Connect to WiFi
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(1000);
    Serial.print(".");
  }
  
  Serial.println("\n✅ WiFi Connected!");
  Serial.print("📡 IP: ");
  Serial.println(WiFi.localIP());
  
  // Start TCP server
  server.begin();
  Serial.println("🚀 Server started on port 8080");
  
  lcd.clear();
  lcd.setCursor(0,0);
  lcd.print("Ready!");
  lcd.setCursor(0,1);
  lcd.print("Wait for Python...");
}

void displayText(const String &s) {
  Serial.print("📟 Displaying: ");
  Serial.println(s);
  
  lcd.clear();
  int len = s.length();
  
  // First line
  int n1 = len < 16 ? len : 16;
  if (n1 > 0) {
    lcd.setCursor(0,0);
    lcd.print(s.substring(0, n1));
  }
  
  // Second line
  if (len > 16) {
    int n2 = ((len - 16) < 16) ? (len - 16) : 16;
    lcd.setCursor(0,1);
    lcd.print(s.substring(16, 16 + n2));
  } else {
    lcd.setCursor(0,1);
    lcd.print("                ");
  }
  
  lastUpdate = millis();
}

void loop() {
  // Handle new client connections
  if (server.hasClient()) {
    if (client.connected()) {
      // Already have a client
      server.available().stop();
    } else {
      client = server.available();
      Serial.println("✅ Python client connected!");
      
      lcd.clear();
      lcd.setCursor(0,0);
      lcd.print("Python Connected");
      lcd.setCursor(0,1);
      lcd.print("Speak now...");
      delay(2000);
    }
  }
  
  // Handle incoming data from Python
  if (client && client.connected()) {
    if (client.available()) {
      String text = client.readStringUntil('\n');
      text.trim();
      
      if (text.length() > 0) {
        Serial.print("🎤 Received: ");
        Serial.println(text);
        displayText(text);
        
        // Send acknowledgment back
        client.println("LCD: " + text);
      }
    }
  }
  
  // Clear display after timeout
  if (lastUpdate && millis() - lastUpdate > CLEAR_AFTER_MS) {
    lcd.clear();
    lastUpdate = 0;
    lcd.setCursor(0,0);
    lcd.print("Ready!");
    lcd.setCursor(0,1);
    lcd.print("Speak now...");
    Serial.println("LCD cleared - waiting for speech");
  }
  
  delay(100);
}