import re
import serial
import pygame
import sys

# --- Configuration ---
SERIAL_PORT = 'COM4'
BAUD_RATE = 115200

# Screen Dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Initialize Pygame
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Joystick Sprite Controller (V2)")
clock = pygame.time.Clock()

# Colors
BACKGROUND_COLOR = (30, 30, 30)      # Dark Gray
SPRITE_IDLE_COLOR = (0, 255, 200)    # Cyan
SPRITE_PRESSED_COLOR = (255, 50, 50) # Red
TEXT_COLOR = (255, 255, 255)

# Sprite Properties
sprite_radius = 25
# Start the sprite in the dead center of the screen
sprite_x = SCREEN_WIDTH // 2
sprite_y = SCREEN_HEIGHT // 2
is_pressed = 0

# Setup Regex to parse your exact format: "X: 512 | Y: 510 | SW: 0"
data_pattern = re.compile(r"X:\s*(\d+)\s*\|\s*Y:\s*(\d+)\s*\|\s*SW:\s*(\d+)")

# Initialize Serial Connection
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.01)
    print(f"Connected to {SERIAL_PORT}")
except Exception as e:
    print(f"Error connecting to {SERIAL_PORT}: {e}")
    sys.exit()

# Font for on-screen debug text
font = pygame.font.SysFont(None, 24)

# --- Main Game Loop ---
running = True
while running:
    # 1. Handle Pygame Events (so windows don't crash when closing)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # 2. Read Serial Data (Clear buffer completely to prevent lag)
    raw_x, raw_y, raw_sw = 512, 512, 0  # Default fallback values
    
    while ser.in_waiting > 0:
        try:
            line = ser.readline().decode('utf-8').strip()
            match = data_pattern.search(line)
            if match:
                raw_x = int(match.group(1))
                raw_y = int(match.group(2))
                raw_sw = int(match.group(3))
        except Exception:
            pass  # Ignore misread/corrupted serial frames

    # 3. Map Arduino range (0 to 1023) to Screen Pixels
    # Pygame (0,0) is top-left. 
    # Arduino joysticks usually have X inverted or Y inverted depending on orientation.
    # If directions feel backward, swap (SCREEN_WIDTH, 0) below.
    
    sprite_x = int((raw_x / 1023.0) * SCREEN_WIDTH)
    sprite_y = int((raw_y / 1023.0) * SCREEN_HEIGHT)
    is_pressed = raw_sw

    # 4. Render Everything
    screen.fill(BACKGROUND_COLOR)

    # Choose sprite color based on the Switch/Z state
    current_color = SPRITE_PRESSED_COLOR if is_pressed == 1 else SPRITE_IDLE_COLOR

    # Draw the Sprite (a circle acting as our hardware cursor)
    pygame.draw.circle(screen, current_color, (sprite_x, sprite_y), sprite_radius)
    
    # Optional: Draw a subtle crosshair in the middle of the sprite
    pygame.draw.line(screen, (0, 0, 0), (sprite_x - 10, sprite_y), (sprite_x + 10, sprite_y), 2)
    pygame.draw.line(screen, (0, 0, 0), (sprite_x, sprite_y - 10), (sprite_x, sprite_y + 10), 2)

    # 5. Overlay Telemetry Text
    telemetry_str = f"X: {raw_x} | Y: {raw_y} | SW (Z): {'PRESSED' if is_pressed else 'IDLE'}"
    text_surface = font.render(telemetry_str, True, TEXT_COLOR)
    screen.blit(text_surface, (15, 15))

    # Update Display
    pygame.display.flip()
    
    # Cap the frame rate at 60 FPS to keep CPU usage low
    clock.tick(60)

# Clean up
ser.close()
pygame.quit()
sys.exit()