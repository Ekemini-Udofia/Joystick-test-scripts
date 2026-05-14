import re
import serial
import collections
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# --- Configuration ---
SERIAL_PORT = 'COM4'
BAUD_RATE = 115200
DATA_POINTS = 200  # Number of points to show on the screen at once

# Deques to store the rolling data
x_data = collections.deque([512] * DATA_POINTS, maxlen=DATA_POINTS)
y_data = collections.deque([512] * DATA_POINTS, maxlen=DATA_POINTS)
sw_data = collections.deque([0] * DATA_POINTS, maxlen=DATA_POINTS)

# Regex pattern to extract numbers from the string: "X: 512 | Y: 510 | SW: 0"
data_pattern = re.compile(r"X:\s*(\d+)\s*\|\s*Y:\s*(\d+)\s*\|\s*SW:\s*(\d+)")

# Initialize Serial Connection
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.1)
    print(f"Connected to {SERIAL_PORT} successfully.")
except Exception as e:
    print(f"Error connecting to {SERIAL_PORT}: {e}")
    exit()

# --- Setup the Plot ---
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
fig.canvas.manager.set_window_title('Live Joystick Data')

# Top plot: Joystick X and Y coordinates
line_x, = ax1.plot(x_data, label='X Axis', color='r')
line_y, = ax1.plot(y_data, label='Y Axis', color='b')
ax1.set_ylim(-50, 1074)  # Give a little breathing room for 0-1023 range
ax1.ylabel = "Analog Value"
ax1.legend(loc="upper left")
ax1.grid(True)
ax1.set_title("Live Joystick Position & Button State")

# Bottom plot: Switch button state (0 or 1)
line_sw, = ax2.plot(sw_data, label='Switch (1=Pressed)', color='g')
ax2.set_ylim(-0.2, 1.2)
ax2.set_yticks([0, 1])
ax2.legend(loc="upper left")
ax2.grid(True)

# --- Animation Update Function ---
def update(frame):
    # Read all available lines from the serial buffer to keep up with the 5ms speed
    while ser.in_waiting > 0:
        try:
            line = ser.readline().decode('utf-8').strip()
            match = data_pattern.search(line)
            
            if match:
                # Extract integers from the match groups
                x_val = int(match.group(1))
                y_val = int(match.group(2))
                sw_val = int(match.group(3))
                
                # Append to our rolling collections
                x_data.append(x_val)
                y_data.append(y_val)
                sw_data.append(sw_val)
        except Exception:
            # Pass over any corrupt frames or decoding errors
            pass

    # Update line data on the graph
    line_x.set_ydata(x_data)
    line_y.set_ydata(y_data)
    line_sw.set_ydata(sw_data)

    return line_x, line_y, line_sw

# Run the animation loop (interval=15ms yields ~60fps layout refreshes)
ani = animation.FuncAnimation(fig, update, interval=15, blit=True)

plt.tight_layout()
plt.show()

# Clean up serial port on close
ser.close()
print("Serial port closed.")