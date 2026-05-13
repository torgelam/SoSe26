from machine import Pin, PWM
from time import sleep, ticks_ms, ticks_diff

# -----------------------------
# Buzzer-Setup (Grove-Port D16)
# -----------------------------
buzzer_pin = Pin(16, Pin.OUT)
buzzer = PWM(buzzer_pin)
buzzer.freq(2000)
buzzer.duty_u16(0)

# -----------------------------
# Vibrationssensor-Setup (SW-420 an D20)
# -----------------------------
vibration = Pin(20, Pin.IN)


test


# ---------------------------
# Button-Setup (Grove Button an D18)
# Grove Button ist active-high (gedrückt = HIGH) -> PULL_DOWN
# Falls dein Button active-low ist: Pin.PULL_UP + IRQ_FALLING
# -----------------------------
button = Pin(18, Pin.IN, Pin.PULL_DOWN)

# -----------------------------
# Konfiguration
# -----------------------------
SAMPLE_WINDOW_MS = 150
MIN_VOLUME = 3000
MAX_VOLUME = 65535
MAX_PULSES = 20
BUTTON_DEBOUNCE_MS = 300

pulse_count = 0
running = False
last_button_press = 0

# -----------------------------
# IRQ-Handler: Vibration zählen
# -----------------------------
def on_vibration(pin):
    global pulse_count
    if running:                 # nur zählen, wenn aktiv
        pulse_count += 1

# -----------------------------
# IRQ-Handler: Button = Start/Stop-Toggle
# -----------------------------
def on_button(pin):
    global running, last_button_press, pulse_count
    now = ticks_ms()
    if ticks_diff(now, last_button_press) < BUTTON_DEBOUNCE_MS:
        return                  # Prellen unterdrücken
    last_button_press = now
    running = not running
    pulse_count = 0
    if running:
        print(">>> START")
    else:
        print(">>> STOP")
        buzzer.duty_u16(0)      # Buzzer sofort stumm

vibration.irq(trigger=Pin.IRQ_FALLING, handler=on_vibration)
button.irq(trigger=Pin.IRQ_RISING, handler=on_button)

# -----------------------------
# Buzzer-Pieps mit variabler Lautstärke
# -----------------------------
def beep(volume):
    buzzer.duty_u16(volume)
    sleep(0.1)
    buzzer.duty_u16(0)

print("Bereit. Button drücken zum Starten/Stoppen...")

try:
    last_sample = ticks_ms()
    while True:
        if running:
            now = ticks_ms()
            if ticks_diff(now, last_sample) >= SAMPLE_WINDOW_MS:
                count = pulse_count
                pulse_count = 0
                last_sample = now

                if count > 0:
                    ratio = min(count / MAX_PULSES, 1.0)
                    volume = int(MIN_VOLUME + (MAX_VOLUME - MIN_VOLUME) * ratio)
                    print("Pulses:", count, "-> Volume:", volume)
                    beep(volume)
        else:
            # Im Stop-Modus: Sample-Timer zurücksetzen, damit beim Neustart
            # nicht direkt eine alte Pause "nachgeholt" wird.
            last_sample = ticks_ms()
        sleep(0.01)
except KeyboardInterrupt:
    buzzer.duty_u16(0)
    buzzer.deinit()
    buzzer_pin.value(0)
    print("Beendet")
