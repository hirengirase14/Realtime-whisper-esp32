#include <ESP32SpeechRecognition.h>
#include <driver/i2s.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// LCD Configuration
LiquidCrystal_I2C lcd(0x27, 16, 2);

// Speech Recognition
ESP32SpeechRecognition sr;

// INMP441 Configuration
#define I2S_SD 32
#define I2S_WS 25
#define I2S_SCK 33

void setup() {
  Serial.begin(115200);
  
  // Initialize LCD
  Wire.begin(21, 22);
  lcd.init();
  lcd.backlight();
  lcd.clear();
  lcd.print("Loading SR...");
  
  // Initialize speech recognition
  sr.begin(I2S_SD, I2S_WS, I2S_SCK);
  
  // Add custom commands
  sr.addCommand("hello", 0);
  sr.addCommand("start", 1);
  sr.addCommand("stop", 2);
  sr.addCommand("yes", 3);
  sr.addCommand("no", 4);
  
  lcd.clear();
  lcd.print("SR Ready!");
  lcd.setCursor(0, 1);
  lcd.print("Say: hello/start");
  
  Serial.println("Speech Recognition Ready!");
}

void loop() {
  int command = sr.listen();
  
  if (command != -1) {
    String result = "";
    
    switch(command) {
      case 0: result = "HELLO"; break;
      case 1: result = "START"; break;
      case 2: result = "STOP"; break;
      case 3: result = "YES"; break;
      case 4: result = "NO"; break;
      default: result = "UNKNOWN";
    }
    
    lcd.clear();
    lcd.print("Heard:");
    lcd.setCursor(0, 1);
    lcd.print(result);
    
    Serial.print("Recognized: ");
    Serial.println(result);
    
    delay(2000);
    
    lcd.clear();
    lcd.print("SR Ready!");
    lcd.setCursor(0, 1);
    lcd.print("Say: hello/start");
  }
  
  delay(100);
}