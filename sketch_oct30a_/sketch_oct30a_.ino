#include <Wire.h>
#include <driver/i2s.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2); // change address if needed

String buf = "";
unsigned long lastUpdate = 0;
const unsigned long CLEAR_AFTER_MS = 8000;

void setup() {
  Serial.begin(115200);
  delay(100);
  Wire.begin(21, 22); // SDA, SCL on ESP32
  lcd.init();
  lcd.backlight();
  lcd.clear();
  lcd.setCursor(0,0);
  lcd.print("Waiting...");
  Serial.println("LCD sketch started");
}

void loop() {
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      Serial.print("RECV: ");
      Serial.println(buf);
      displayBuffer(buf);
      buf = "";
      lastUpdate = millis();
    } else if (c >= 32) {
      buf += c;
    }
  }

  if (lastUpdate && millis() - lastUpdate > CLEAR_AFTER_MS) {
    lcd.clear();
    lastUpdate = 0;
    lcd.setCursor(0,0);
    lcd.print("Waiting...");
    Serial.println("LCD cleared due to timeout");
  }
}

void displayBuffer(const String &s) {
  lcd.clear();
  int len = s.length();
  int n1 = len < 16 ? len : 16;
  if (n1 > 0) {
    lcd.setCursor(0,0);
    lcd.print(s.substring(0, n1));
  }
  if (len > 16) {
    int n2 = ((len - 16) < 16) ? (len - 16) : 16;
    lcd.setCursor(0,1);
    lcd.print(s.substring(16, 16 + n2));
  } else {
    lcd.setCursor(0,1);
    lcd.print("                ");
  }
}