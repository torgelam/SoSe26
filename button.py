from machine import Pin
from time import sleep

# --- Pin setup ---
button = Pin(16, Pin.IN, Pin.PULL_UP)  # Grove button input (active LOW)
led = Pin("LED", Pin.OUT)              # Onboard LED or Grove LED

state = 0
print("Press and hold the button to turn on the LED.")

while True:
    if button.value() == 1:  # Button pressed
        state = not state
        led.value(state)         # Turn LED on
        while button.value() == 1:
            sleep(0.05)
    sleep(0.05)
    