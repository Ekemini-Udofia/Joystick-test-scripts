import re
import serial
import pygame
import sys

# --- Configuration ---
SERIAL_PORT = 'COM4'
BAUD_RATE = 115200

SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768

# Initialize Pygame
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Dual Joystick - Lag Free Fix")
clock = pygame.time.Clock()

# Colors
BACKGROUND_COLOR = (20, 24, 33)
TEXT_COLOR = (240, 240, 245)
COLOR_IDLE_1 = (0, 255, 150)       
COLOR_PRESS_1 = (255, 200, 0)      
COLOR_IDLE_2 = (180, 100, 255)     
COLOR_PRESS_2 = (255, 50, 120)     

# Fonts
font = pygame.font.SysFont(None, 24)

# Global variables to track state
p1_x, p1_y, p1_sw = 512, 512, 0
p2_x, p2_y, p2_sw = 512, 512, 0

# Regex patterns
p1_pattern = re.compile(r"X1:\s*(\d+)\s*\|\s*Y1:\s*(\d+)\s*\|\s*SW1:\s*(\d+)")
p2_pattern = re.compile(r"X2:\s*(\d+)\s*\|\s*Y2:\s*(\d+)\s*\|\s*SW2:\s*(\d+)")

# Initialize Serial with a tiny timeout and a larger input buffer
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.001)
    ser.set_buffer_size(rx_size=4096) # Expand buffer to prevent hardware overflow
    print(f"Connected to {SERIAL_PORT} successfully.")
except Exception as e:
    print(f"Error connecting to {SERIAL_PORT}: {e}")
    sys.exit()

def draw_crosshair_sprite(surface, color, center_x, center_y, radius, is_pressed):
    pygame.draw.circle(surface, color, (center_x, center_y), radius, width=3)
    if is_pressed:
        pygame.draw.circle(surface, color, (center_x, center_y), radius - 12)
    else:
        pygame.draw.circle(surface, color, (center_x, center_y), 4)

    pygame.draw.line(surface, color, (center_x - radius - 5, center_y), (center_x - 8, center_y), 2)
    pygame.draw.line(surface, color, (center_x + 8, center_y), (center_x + radius + 5, center_y), 2)
    pygame.draw.line(surface, color, (center_x, center_y - radius - 5), (center_x, center_y - 8), 2)
    pygame.draw.line(surface, color, (center_x, center_y + 8), (center_x, center_y + radius + 5), 2)

# --- Main Loop ---
running = True
while running:
    # 1. ALWAYS handle OS events first so the window doesn't freeze
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # 2. FIXED SERIAL READING: Read a maximum of 20 lines per frame.
    # This prevents Python from getting stuck in an infinite loop if data arrives too fast.
    lines_read = 0
    while ser.in_waiting > 0 and lines_read < 20:
        lines_read += 1
        try:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            
            m1 = p1_pattern.search(line)
            if m1:
                p1_x = int(m1.group(1))
                p1_y = int(m1.group(2))
                p1_sw = int(m1.group(3))
                continue
                
            m2 = p2_pattern.search(line)
            if m2:
                p2_x = int(m2.group(1))
                p2_y = int(m2.group(2))
                p2_sw = int(m2.group(3))
                
        except Exception:
            pass 

    # 3. Scale math
    s1_pos_x = int((p1_x / 1023.0) * SCREEN_WIDTH)
    s1_pos_y = int((p1_y / 1023.0) * SCREEN_HEIGHT)
    s2_pos_x = int((p2_x / 1023.0) * SCREEN_WIDTH)
    s2_pos_y = int((p2_y / 1023.0) * SCREEN_HEIGHT)

    # 4. Render Phase
    screen.fill(BACKGROUND_COLOR)

    color_p1 = COLOR_PRESS_1 if p1_sw else COLOR_IDLE_1
    color_p2 = COLOR_PRESS_2 if p2_sw else COLOR_IDLE_2

    draw_crosshair_sprite(screen, color_p1, s1_pos_x, s1_pos_y, radius=25, is_pressed=p1_sw)
    draw_crosshair_sprite(screen, color_p2, s2_pos_x, s2_pos_y, radius=25, is_pressed=p2_sw)

    # Display Text UI
    t1 = font.render(f"P1 -> X: {p1_x:04d} | Y: {p1_y:04d} | SW: {p1_sw}", True, color_p1)
    t2 = font.render(f"P2 -> X: {p2_x:04d} | Y: {p2_y:04d} | SW: {p2_sw}", True, color_p2)
    screen.blit(t1, (20, 20))
    screen.blit(t2, (20, 45))

    pygame.display.flip()
    
    # Tick at 60 FPS
    clock.tick(60)

ser.close()
pygame.quit()
sys.exit()