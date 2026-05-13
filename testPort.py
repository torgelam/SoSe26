"""
Port-Tester für den Grove Shield for Pi Pico v1.0
=================================================
Prueft, an welchen Grove-Ports etwas angeschlossen ist:
  - I2C0 (GP8 / GP9)  -> scannt nach Geraeten
  - I2C1 (GP6 / GP7)  -> scannt nach Geraeten
  - Digitale Ports D16, D18, D20 (+ jeweils Nachbar-Pin)
  - Analoge Ports A0 (GP26), A1 (GP27), A2 (GP28)

Einmal ausfuehren -> Bericht im Terminal.
"""

from machine import Pin, I2C, ADC
from time import sleep

# -----------------------------
# Konfiguration: welche Ports werden geprueft?
# -----------------------------
I2C_BUSES = [
    # (busnr, sda_gp, scl_gp, label)
    (0, 8, 9, "I2C0  (Grove I2C0)"),
    (1, 6, 7, "I2C1  (Grove I2C1)"),
]

DIGITAL_PINS = [
    # (gpio_nr, label)
    (16, "D16"),
    (17, "D17 (Nachbar von D16)"),
    (18, "D18"),
    (19, "D19 (Nachbar von D18)"),
    (20, "D20"),
    (21, "D21 (Nachbar von D20)"),
]

ANALOG_PINS = [
    # (gpio_nr, adc_channel, label)
    (26, 0, "A0  (GP26)"),
    (27, 1, "A1  (GP27)"),
    (28, 2, "A2  (GP28)"),
]

# Bekannte I2C-Adressen -> Klartextname
KNOWN_I2C = {
    0x51: "RTC PCF8563 (Grove RTC v1.2)",
    0x68: "RTC DS1307 / MPU6050",
    0x76: "BME280 / BMP280",
    0x77: "BME280 / BMP280 (alt. Adresse)",
    0x3C: "OLED SSD1306",
    0x3D: "OLED SSD1306 (alt.)",
    0x29: "VL53L0X / TCS34725",
    0x53: "ADXL345",
    0x40: "INA219 / Si7021 / HTU21",
}


def line(char="-", n=60):
    print(char * n)


def scan_i2c():
    print("\n=== I2C-Scan ===")
    for bus, sda, scl, label in I2C_BUSES:
        print(f"\n[{label}]  SDA=GP{sda}  SCL=GP{scl}")
        try:
            i2c = I2C(bus, sda=Pin(sda), scl=Pin(scl), freq=100000)
            devices = i2c.scan()
            if devices:
                for addr in devices:
                    name = KNOWN_I2C.get(addr, "unbekanntes Geraet")
                    print(f"   -> 0x{addr:02X}  ({name})")
            else:
                print("   (kein Geraet gefunden)")
        except Exception as e:
            print(f"   FEHLER: {e}")


def scan_digital():
    print("\n=== Digitale Ports ===")
    print("Liest den aktuellen Pegel jedes D-Pins (HIGH/LOW).")
    print("Hinweis: ohne externen Pull kann ein offener Pin schweben.\n")
    for gp, label in DIGITAL_PINS:
        try:
            # ohne Pull -> zeigt echten externen Pegel, wenn etwas treibt
            p = Pin(gp, Pin.IN)
            val_open = p.value()

            # mit Pull-Up -> wenn extern auf LOW gezogen -> Pin ist verbunden
            p = Pin(gp, Pin.IN, Pin.PULL_UP)
            sleep(0.01)
            val_pu = p.value()

            # mit Pull-Down -> wenn extern auf HIGH gezogen -> Pin ist verbunden
            p = Pin(gp, Pin.IN, Pin.PULL_DOWN)
            sleep(0.01)
            val_pd = p.value()

            if val_pu == 0:
                state = "extern auf LOW gezogen  (Sensor/Button aktiv-low?)"
            elif val_pd == 1:
                state = "extern auf HIGH gezogen (Sensor/Button aktiv-high?)"
            else:
                state = "floating (vermutlich nichts angeschlossen)"

            print(f"GP{gp:<2} {label:<28} open={val_open}  pu={val_pu}  pd={val_pd}  -> {state}")
        except Exception as e:
            print(f"GP{gp}: FEHLER {e}")


def scan_analog():
    print("\n=== Analoge Ports ===")
    print("Liest ADC-Wert (0..65535) und Spannung (0..3.3V).")
    print("Floating-Pins liefern oft instabile Mittelwerte um ~30000.\n")
    for gp, ch, label in ANALOG_PINS:
        try:
            adc = ADC(Pin(gp))
            # Mittelwert ueber ein paar Messungen
            samples = [adc.read_u16() for _ in range(8)]
            avg = sum(samples) // len(samples)
            volt = avg * 3.3 / 65535
            # Schaetzung, ob etwas dran haengt
            spread = max(samples) - min(samples)
            if avg < 200:
                hint = "nahe 0V (evtl. GND / kein Signal)"
            elif avg > 65000:
                hint = "nahe 3.3V (evtl. Pull-Up / VCC)"
            elif spread > 3000:
                hint = "stark schwankend -> wahrscheinlich floating"
            else:
                hint = "stabiler Zwischenwert -> vermutlich Sensor angeschlossen"
            print(f"GP{gp} {label:<14} avg={avg:>5}  ~{volt:.2f}V  spread={spread:<5}  -> {hint}")
        except Exception as e:
            print(f"GP{gp}: FEHLER {e}")


def main():
    line("=")
    print(" Grove Shield for Pi Pico v1.0 - Port-Tester")
    line("=")

    scan_i2c()
    scan_digital()
    scan_analog()

    print()
    line("=")
    print(" Scan fertig.")
    line("=")


main()
