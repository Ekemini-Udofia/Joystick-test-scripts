# Arduino Joystick Serial Visualizer

A real-time Python application using Pygame to visualize telemetry data from analog joysticks. This project supports both single and dual joystick configurations.

## Hardware Setup
* **Joysticks:** Analog X/Y potentiometers with a digital pushbutton (SW).
* **Connection:** Arduino connected via USB (Default: **COM4** at **115200 Baud**).
* **Input:** Analog pins (A0, A1, etc.) and Digital pins with `INPUT_PULLUP`.

---

## Expected Serial Data Formats

The Python scripts use Regular Expressions to parse incoming strings. Ensure your Arduino code matches these exact patterns (including spaces and pipe `|` symbols).

### 1. Single Joystick Format
For use with the single-sprite visualizer. The output should be a single line:
**Format:** `X: [0-1023] | Y: [0-1023] | SW: [0-1]`

**Example Arduino Code:**
```cpp
Serial.print("X: ");  Serial.print(xVal);
Serial.print(" | Y: "); Serial.print(yVal);
Serial.print(" | SW: "); Serial.println(!swState);

```

### 2. Dual Joystick Format

For use with the dual-sprite visualizer. The output must be **two separate lines** sent sequentially:
**Format:**
`X1: [0-1023] | Y1: [0-1023] | SW1: [0-1]`
`X2: [0-1023] | Y2: [0-1023] | SW2: [0-1]`

**Example Arduino Code:**

```cpp
// Joystick 1
Serial.print("X1: ");  Serial.print(x1Val);
Serial.print(" | Y1: "); Serial.print(y1Val);
Serial.print(" | SW1: "); Serial.println(!sw1State);

// Joystick 2
Serial.print("X2: ");  Serial.print(x2Val);
Serial.print(" | Y2: "); Serial.print(y2Val);
Serial.print(" | SW2: "); Serial.println(!sw2State);

```

---

## Installation & Requirements

1. **Python 3.x** installed.
2. **Dependencies:**
```bash
pip install pygame pyserial


```



```

## Usage
1. Connect your Arduino and note the COM port.
2. Update the `SERIAL_PORT` variable in the Python script if it is not `COM4`.
3. Close the Arduino Serial Monitor.
4. Run the desired script:
   ```bash
   python joystickv2.py  # Single Joystick
   python joystickv2_double.py  # Dual Joystick
   

```

## Notes

* **Inversion:** If the sprite moves opposite to your stick, invert the mapping in Python: `pos = SCREEN_SIZE - mapped_val`.
* **Performance:** The scripts include a buffer-clearing loop to prevent lag caused by the high 5ms update rate of the Arduino.

```


