#include <ArduinoBLE.h>
#include <Wire.h>
#include "Arduino_SensorKit.h"

#define Environment Environment_I2C

BLEService sensorService("12345678-1234-5678-1234-56789abc0000");

BLEByteCharacteristic startChar("12345678-1234-5678-1234-56789abc0004", BLEWrite);
BLEFloatCharacteristic tempChar("12345678-1234-5678-1234-56789abc0001", BLERead | BLENotify);
BLEFloatCharacteristic humChar("12345678-1234-5678-1234-56789abc0002", BLERead | BLENotify);
BLEFloatCharacteristic presChar("12345678-1234-5678-1234-56789abc0003", BLERead | BLENotify);
BLEUnsignedCharCharacteristic counterChar("12345678-1234-5678-1234-56789abc0005", BLERead | BLENotify);

bool started = false;
unsigned char counter = 0;

void setup() {
  Serial.begin(9600);
  while (!Serial);

  Wire.begin();
  Environment.begin();
  Pressure.begin();

  Oled.begin();
  Oled.setFlipMode(true);
  Oled.setFont(u8x8_font_chroma48medium8_r);
  Oled.clear();
  Oled.setCursor(0, 0);
  Oled.print("En attente...");

  if (!BLE.begin()) {
    Serial.println("❌ BLE init failed");
    while (1);
  }

  BLE.setLocalName("ArduinoUNO-BLE");
  BLE.setAdvertisedService(sensorService);

  sensorService.addCharacteristic(startChar);
  sensorService.addCharacteristic(tempChar);
  sensorService.addCharacteristic(humChar);
  sensorService.addCharacteristic(presChar);
  sensorService.addCharacteristic(counterChar);

  BLE.addService(sensorService);
  BLE.advertise();

  Serial.println("🔵 BLE prêt — attente de connexion");
}

void loop() {
  BLEDevice central = BLE.central();

  if (central) {
    Serial.print("📲 Connecté à : ");
    Serial.println(central.address());

    Oled.clear();
    Oled.setCursor(0, 0);
    Oled.print("BLE: Connecte");

    started = false;
    startChar.writeValue(0);

    while (central.connected() && !started) {
      if (startChar.written() && startChar.value() == 1) {
        started = true;
        Serial.println("🚀 Signal reçu → démarrage mesures");
      }
      delay(100);
    }

    while (central.connected() && started) {
      float humidity = Environment.readHumidity();
      float temperature = Environment.readTemperature();
      float pressure_hPa = Pressure.readPressure() / 100.0;

      if (!isnan(temperature) && !isnan(humidity) && !isnan(pressure_hPa)) {
        tempChar.writeValue(temperature);
        humChar.writeValue(humidity);
        presChar.writeValue(pressure_hPa);

        counter++;
        counterChar.writeValue(counter);

        Serial.print("📡 T: "); Serial.print(temperature, 1);
        Serial.print(" C | H: "); Serial.print(humidity, 1);
        Serial.print(" % | P: "); Serial.print(pressure_hPa, 1);
        Serial.print(" hPa | Cpt: "); Serial.println(counter);

        // OLED
        Oled.clear();
        Oled.setCursor(0, 0);
        Oled.print("Temp: ");
        Oled.print(temperature, 2); Oled.print(" C");
        Oled.setCursor(0, 1);
        Oled.print("Hum: ");
        Oled.print(humidity, 2); Oled.print(" %");
        Oled.setCursor(0, 2);
        Oled.print("Pres: ");
        Oled.print(pressure_hPa, 1); Oled.print(" hPa");

        Oled.refreshDisplay();
      }

      delay(10000);
    }

    Serial.println("❌ Déconnecté");
    Oled.clear();
    Oled.setCursor(0, 0);
    Oled.print("BLE: En attente...");
  }
}
