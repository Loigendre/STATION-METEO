import asyncio
import csv
import struct
from datetime import datetime
from pathlib import Path
from bleak import BleakClient, BleakScanner

# === UUIDs BLE
START_UUID   = "12345678-1234-5678-1234-56789abc0004"
TEMP_UUID    = "12345678-1234-5678-1234-56789abc0001"
HUM_UUID     = "12345678-1234-5678-1234-56789abc0002"
PRES_UUID    = "12345678-1234-5678-1234-56789abc0003"
COUNTER_UUID = "12345678-1234-5678-1234-56789abc0005"

# === CSV file path
csv_filename = Path(__file__).resolve().parent / "ReceiverLocalBT.csv"
if not csv_filename.exists():
    with open(csv_filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Timestamp", "Temperature (C)", "Humidity (%)", "Pressure (hPa)"])

# === Convert bytes to float (float32 little endian)
def parse_float(value_bytes):
    return struct.unpack('<f', value_bytes)[0]

# === Global state for incoming values
latest = {"temp": None, "hum": None, "pres": None}

# === Callback functions
def handle_temp(_, data):
    latest["temp"] = parse_float(data)

def handle_hum(_, data):
    latest["hum"] = parse_float(data)

def handle_pres(_, data):
    latest["pres"] = parse_float(data)

def handle_counter(_, data):
    if all(v is not None for v in latest.values()):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(csv_filename, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, latest["temp"], latest["hum"], latest["pres"]])
        print(f"🟢 {timestamp} | Temp: {latest['temp']:.1f}°C | Hum: {latest['hum']:.1f}% | Pres: {latest['pres']:.1f} hPa")

# === Main function
async def run():
    print("🔍 Recherche de l'Arduino BLE...")
    devices = await BleakScanner.discover(timeout=5)
    arduino = next((d for d in devices if d.name and "ArduinoUNO-BLE" in d.name), None)

    if not arduino:
        print("❌ Arduino 'ArduinoUNO-BLE' introuvable.")
        return

    print(f"✅ Appareil trouvé : {arduino.name} ({arduino.address})")

    async with BleakClient(arduino.address) as client:
        print("📡 Connecté. Activation des notifications BLE...")

        # 🔄 Start listening first
        await client.start_notify(TEMP_UUID, handle_temp)
        await client.start_notify(HUM_UUID, handle_hum)
        await client.start_notify(PRES_UUID, handle_pres)
        await client.start_notify(COUNTER_UUID, handle_counter)

        print("🚀 Envoi du signal de démarrage...")
        await client.write_gatt_char(START_UUID, bytearray([1]))

        print("📬 En attente des données. Ctrl+C pour quitter.")
        while True:
            await asyncio.sleep(1)

try:
    asyncio.run(run())
except KeyboardInterrupt:
    print("\n🛑 Arrêté par l'utilisateur.")
