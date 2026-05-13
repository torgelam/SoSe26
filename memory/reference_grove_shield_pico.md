---
name: Grove Shield for Pi Pico v1.0 — I2C-Pinbelegung
description: I2C-Portzuordnung auf dem Grove Shield for Pi Pico v1.0, vom Nutzer bestätigt
type: reference
---

Auf dem **Grove Shield for Pi Pico v1.0** (Seeed Studio) ist der **I2C0-Port** wie folgt verdrahtet:

- **SDA = GP8**
- **SCL = GP9**

**Why:** Der RP2040 erlaubt für I2C0 mehrere Pin-Kombinationen (GP0/1, GP4/5, GP8/9, GP12/13, GP16/17, GP20/21). Die offizielle Seeed-Doku ist nicht überall eindeutig; der Nutzer hat GP8/9 als die tatsächlich auf dem Shield verlötete Variante bestätigt.

**How to apply:** Bei MicroPython-Code für dieses Projekt immer `I2C(0, sda=Pin(8), scl=Pin(9), freq=100000)` verwenden, wenn ein I2C0-Grove-Port am Shield genutzt wird. Nicht die Pico-Defaults GP4/GP5 annehmen.

Für I2C1 auf demselben Shield steht weiterhin GP6/GP7 im Raum — falls relevant, beim Nutzer rückversichern.
