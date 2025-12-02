import time
import board
import busio
import random
import displayio
import terminalio
from digitalio import DigitalInOut, Direction, Pull
from adafruit_display_text import label
import i2cdisplaybus
import adafruit_displayio_ssd1306
import adafruit_adxl34x
import neopixel
from rotary_encoder import RotaryEncoder

# -------- Release any previous display --------
displayio.release_displays()

# -------- Shared I2C (OLED + ADXL345) --------
i2c = busio.I2C(board.SCL, board.SDA)

# -------- OLED Setup --------
display_bus = i2cdisplaybus.I2CDisplayBus(i2c, device_address=0x3C)
display = adafruit_displayio_ssd1306.SSD1306(display_bus, width=128, height=64)

SCREEN_WIDTH = 128
SCREEN_HEIGHT = 64

# -------- Accelerometer --------
accelerometer = adafruit_adxl34x.ADXL345(i2c)

# -------- Encoder + Button --------
encoder = RotaryEncoder(board.D2, board.D3, debounce_ms=1)

button = DigitalInOut(board.D1)
button.direction = Direction.INPUT
button.pull = Pull.UP  # active LOW

# -------- NeoPixel --------
pixels = neopixel.NeoPixel(board.D10, 1, brightness=0.4, auto_write=True)

COLOR_IDLE    = (0,   0,   0)
COLOR_START   = (0, 150,   0)
COLOR_CORRECT = (0, 255, 255)  # level cleared (cyan)
COLOR_WRONG   = (255, 0,   0)  # hit star / game over
COLOR_WIN     = (0, 255, 0)    # final victory (green)

pixels[0] = COLOR_IDLE

# -------- Game Constants --------
LEVEL_COUNT = 10

# Number of stars per level for each difficulty
STAR_COUNTS = {
    "Easy":   [2, 3, 3, 4, 4, 5, 5, 6, 6, 7],
    "Medium": [3, 4, 5, 5, 6, 7, 7, 8, 9, 10],
    "Hard":   [4, 5, 6, 7, 8, 9, 10, 11, 12, 13],
}

# Speed per level (y pixels per frame)
LEVEL_SPEEDS = {
    "Easy":   [1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4, 2.6, 2.8],
    "Medium": [1.5, 1.8, 2.1, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.2],
    "Hard":   [2.0, 2.4, 2.8, 3.2, 3.6, 4.0, 4.4, 4.8, 5.2, 5.6],
}

# Scoring system
POINTS_PER_STAR_DODGED = 10
LEVEL_COMPLETION_BONUS = 50
DIFFICULTY_MULTIPLIER = {
    "Easy": 1.0,
    "Medium": 1.5,
    "Hard": 2.0,
}

# How strongly tilt moves the ship (tuneable)
SHIP_TILT_GAIN = 12.0  # bigger = more sensitive to tilt
SHIP_VERTICAL_GAIN = 8.0  # vertical movement sensitivity
SHIP_VERTICAL_RANGE = 10  # max pixels ship can move up/down from base position

# High score tracking
high_score = 0


# ===========================================
#   Utility
# ===========================================
def clear_group(group):
    while len(group) > 0:
        group.pop()


# ===========================================
#   Splash Screen
# ===========================================
root_group = displayio.Group()
display.root_group = root_group

def starfield_warp(duration=2.0, num_stars=20):
    clear_group(root_group)
    stars = []
    for _ in range(num_stars):
        s = label.Label(terminalio.FONT, text=".", color=0xFFFFFF)
        s.x = random.randint(0, SCREEN_WIDTH - 1)
        s.y = random.randint(0, SCREEN_HEIGHT - 1)
        root_group.append(s)
        stars.append(s)
    start = time.monotonic()
    while time.monotonic() - start < duration:
        for s in stars:
            s.y += 3
            if s.y > SCREEN_HEIGHT:
                s.y = 0
                s.x = random.randint(0, SCREEN_WIDTH - 1)
        time.sleep(0.03)

def rocket_flyby():
    clear_group(root_group)
    rocket = label.Label(terminalio.FONT, text=">==>", color=0xFFFFFF)
    rocket.y = SCREEN_HEIGHT // 2
    root_group.append(rocket)
    for x in range(-20, SCREEN_WIDTH + 20, 3):
        rocket.x = x
        time.sleep(0.03)

def slide_in_title():
    clear_group(root_group)
    title = label.Label(terminalio.FONT, text="SPACE NAVIGATOR", color=0xFFFFFF)
    y = 23
    for x in range(-150, 20, 4):
        clear_group(root_group)
        title.x = x
        title.y = y
        root_group.append(title)
        time.sleep(0.03)
    clear_group(root_group)
    title.x = 20
    title.y = 23
    root_group.append(title)
    return title

def twinkling_stars_behind_title(title_label, duration=2.0, num_stars=12):
    stars = []
    for _ in range(num_stars):
        s = label.Label(terminalio.FONT, text=".", color=0xFFFFFF)
        s.x = random.randint(0, SCREEN_WIDTH - 1)
        s.y = random.randint(30, SCREEN_HEIGHT - 5)
        root_group.append(s)
        stars.append(s)
    start = time.monotonic()
    while time.monotonic() - start < duration:
        for s in stars:
            if random.random() < 0.2:
                s.hidden = not s.hidden
        time.sleep(0.15)

    for s in stars:
        s.hidden = False

def blink_press_to_start(blinks=3):
    prompt = label.Label(terminalio.FONT, text="Press Button to Start", color=0xFFFFFF)
    prompt.x = 3
    prompt.y = SCREEN_HEIGHT - 10
    for _ in range(blinks):
        root_group.append(prompt)
        time.sleep(0.3)
        root_group.remove(prompt)
        time.sleep(0.3)
    root_group.append(prompt)

def wait_for_button_press():
    while True:
        if not button.value:  # pressed
            time.sleep(0.2)
            return
        time.sleep(0.01)

def run_splash():
    global high_score
    display.root_group = root_group
    starfield_warp()
    rocket_flyby()
    title = slide_in_title()
    
    # Show high score if exists
    if high_score > 0:
        hs_label = label.Label(terminalio.FONT, text=f"High: {high_score}", color=0xFFFFFF)
        hs_label.x = 35
        hs_label.y = 40
        root_group.append(hs_label)
    
    twinkling_stars_behind_title(title)
    blink_press_to_start(blinks=3)
    wait_for_button_press()
    clear_group(root_group)


# ===========================================
#   Simple Start Screen (no animation)
# ===========================================
def show_start_screen():
    """
    Simple start screen without animation for restarts
    """
    global high_score
    clear_group(root_group)
    display.root_group = root_group
    
    title = label.Label(terminalio.FONT, text="SPACE NAVIGATOR", color=0xFFFFFF)
    title.x = 20
    title.y = 23
    root_group.append(title)
    
    # Show high score
    if high_score > 0:
        hs_label = label.Label(terminalio.FONT, text=f"High Score: {high_score}", color=0xFFFFFF)
        hs_label.x = 20
        hs_label.y = 40
        root_group.append(hs_label)
    
    prompt = label.Label(terminalio.FONT, text="Press Button to Start", color=0xFFFFFF)
    prompt.x = 3
    prompt.y = SCREEN_HEIGHT - 10
    root_group.append(prompt)
    
    wait_for_button_press()
    clear_group(root_group)


# ===========================================
#   Difficulty Menu
# ===========================================
OPTIONS = ["Easy", "Medium", "Hard"]

menu_group = displayio.Group()

title_text = "Select Difficulty"
title_label = label.Label(terminalio.FONT, text=title_text, color=0xFFFFFF)
title_label.x = (SCREEN_WIDTH - len(title_text) * 6) // 2
title_label.y = 10
menu_group.append(title_label)

opt_labels = []
y = 30
OFFSET = 4

for opt in OPTIONS:
    lbl = label.Label(terminalio.FONT, text="  " + opt, color=0xFFFFFF)
    lbl.y = y
    time.sleep(0.001)
    text_width = lbl.bounding_box[2]
    lbl.x = (SCREEN_WIDTH - text_width) // 2 - OFFSET
    menu_group.append(lbl)
    opt_labels.append(lbl)
    y += 14

def update_menu(selected):
    for i, lbl in enumerate(opt_labels):
        prefix = "> " if i == selected else "  "
        lbl.text = prefix + OPTIONS[i]
        time.sleep(0.001)
        text_width = lbl.bounding_box[2]
        lbl.x = (SCREEN_WIDTH - text_width) // 2 - OFFSET

def select_difficulty():
    display.root_group = menu_group
    selected = 0
    last_val = encoder.position
    update_menu(selected)

    while True:
        encoder.update()
        val = encoder.position

        if val != last_val:
            if val > last_val:
                selected = min(selected + 1, len(OPTIONS) - 1)
            else:
                selected = max(selected - 1, 0)
            update_menu(selected)
            last_val = val

        if not button.value:
            time.sleep(0.25)
            return OPTIONS[selected]

        time.sleep(0.01)


# ===========================================
#   Accelerometer Calibration
# ===========================================
def show_calibration_screen():
    g = displayio.Group()
    display.root_group = g
    msg = label.Label(terminalio.FONT, text="Calibrating...", color=0xFFFFFF)
    msg.x = 20
    msg.y = 32
    g.append(msg)

def calibrate_accelerometer(samples=20):
    total_x = total_y = total_z = 0
    for _ in range(samples):
        x, y, z = accelerometer.acceleration
        total_x += x
        total_y += y
        total_z += z
        time.sleep(0.02)
    return {
        "x": total_x / samples,
        "y": total_y / samples,
        "z": total_z / samples,
    }


# ===========================================
#   Ship Bitmap
# ===========================================
def create_ship_bitmap():
    """
    Create a small triangle ship near bottom of screen.
    Ship size: width ~11, height ~6
    """
    ship_w = 11
    ship_h = 6
    bitmap = displayio.Bitmap(ship_w, ship_h, 2)
    palette = displayio.Palette(2)
    palette[0] = 0x000000
    palette[1] = 0xFFFFFF

    # Triangle shaped like:
    #      *
    #     ***
    #    *****
    #   *******
    #  *********
    # ***********
    cx = ship_w // 2
    for y in range(ship_h):
        half = y + 1
        for x in range(ship_w):
            if (cx - half) <= x <= (cx + half):
                bitmap[x, y] = 1
            else:
                bitmap[x, y] = 0

    tile = displayio.TileGrid(bitmap, pixel_shader=palette, x=0, y=0)
    return tile, ship_w, ship_h


# ===========================================
#   Game: Star Dodge
# ===========================================
class Star:
    def __init__(self, x, y, speed):
        self.label = label.Label(terminalio.FONT, text="*", color=0xFFFFFF)
        self.label.x = x
        self.label.y = int(y)
        self.y_float = y
        self.speed = speed
        self.dodged = False  # Track if star was successfully dodged
    
    def update(self):
        self.y_float += self.speed
        self.label.y = int(self.y_float)
    
    def is_off_screen(self):
        return self.label.y > SCREEN_HEIGHT


def get_closest_star_distance(stars, ship_x_center, ship_y):
    """
    Calculate the distance from the ship to the closest star.
    Returns the minimum distance, or a large number if no stars are close.
    """
    min_distance = 999
    for star in stars:
        if not star.is_off_screen():
            dx = star.label.x - ship_x_center
            dy = star.label.y - ship_y
            distance = (dx * dx + dy * dy) ** 0.5
            if distance < min_distance:
                min_distance = distance
    return min_distance

def update_proximity_color(distance):
    """
    Update NeoPixel color based on proximity to nearest star.
    Green = safe/far, Yellow = getting closer, Orange = danger
    """
    if distance > 30:
        pixels[0] = (0, 150, 0)  # Green - safe
    elif distance > 20:
        pixels[0] = (150, 150, 0)  # Yellow - getting closer
    else:
        pixels[0] = (255, 50, 0)  # Orange - danger!

def play_star_game(difficulty, baseline):
    """
    10 levels. Each level:
      - multiple stars (*) fall from top
      - player ship at bottom moves with tilt
      - if any star hits ship => Game Over
      - if all stars escape below screen => next level
      - if player doesn't move within 5 seconds => Game Over
      - NeoPixel shows proximity to nearest star
      - Score increases for dodging stars and completing levels
    """
    speeds = LEVEL_SPEEDS[difficulty]
    star_counts = STAR_COUNTS[difficulty]
    multiplier = DIFFICULTY_MULTIPLIER[difficulty]
    
    score = 0

    game_group = displayio.Group()
    display.root_group = game_group

    # --- HUD text ---
    level_label = label.Label(terminalio.FONT, text="", color=0xFFFFFF, x=2, y=8)
    game_group.append(level_label)
    
    # --- Score display (right upper corner) ---
    score_label = label.Label(terminalio.FONT, text="0", color=0xFFFFFF, x=0, y=8)
    game_group.append(score_label)

    # --- Ship ---
    ship_tile, ship_w, ship_h = create_ship_bitmap()
    ship_y_base = SCREEN_HEIGHT - ship_h - 2  # Base Y position
    ship_tile.y = ship_y_base
    # start roughly centered
    ship_x_center = SCREEN_WIDTH // 2
    ship_tile.x = ship_x_center - ship_w // 2
    game_group.append(ship_tile)

    pixels[0] = (0, 150, 0)  # Start with green (safe)

    for level in range(1, LEVEL_COUNT + 1):
        level_label.text = f"L{level}"

        # Create stars for this level
        num_stars = star_counts[level - 1]
        speed = speeds[level - 1]
        stars = []
        
        for i in range(num_stars):
            # Stagger the starting positions vertically to avoid clustering
            x = random.randint(5, SCREEN_WIDTH - 10)
            y = -10 - (i * 15)  # Spread them out vertically
            star = Star(x, y, speed)
            stars.append(star)
            game_group.append(star.label)

        # --- Level loop: stars fall, ship tilts horizontally ---
        level_alive = True
        level_start_time = time.monotonic()
        last_ship_x = ship_x_center
        last_ship_y = ship_y_base
        player_has_moved = False
        
        while level_alive:
            # 1) Update ship position based on tilt
            x_raw, y_raw, z_raw = accelerometer.acceleration

            # Horizontal control: use Y axis (left/right tilt)
            dy = y_raw - baseline["y"]
            ship_x_center = SCREEN_WIDTH // 2 + int(dy * SHIP_TILT_GAIN)

            # Clamp ship X position to screen border
            ship_x_center = max(ship_w // 2, min(SCREEN_WIDTH - ship_w // 2, ship_x_center))
            ship_tile.x = ship_x_center - ship_w // 2
            
            # Vertical control: use X axis (forward/backward tilt)
            dx = x_raw - baseline["x"]
            ship_y_offset = int(dx * SHIP_VERTICAL_GAIN)
            
            # Clamp vertical movement to limited range
            ship_y_offset = max(-SHIP_VERTICAL_RANGE, min(SHIP_VERTICAL_RANGE, ship_y_offset))
            ship_y_current = ship_y_base + ship_y_offset
            
            # Make sure ship stays on screen
            ship_y_current = max(ship_h, min(SCREEN_HEIGHT - ship_h, ship_y_current))
            ship_tile.y = ship_y_current
            
            # Check if player has moved (at least 3 pixels from starting position in either direction)
            if abs(ship_x_center - last_ship_x) > 3 or abs(ship_y_current - last_ship_y) > 3:
                player_has_moved = True
            
            # Check for 5-second timeout if player hasn't moved
            if not player_has_moved and (time.monotonic() - level_start_time) > 5.0:
                # Timeout! Game Over
                pixels[0] = COLOR_WRONG  # Red for game over
                # Clean up stars from display
                for s in stars:
                    game_group.remove(s.label)
                time.sleep(0.4)
                pixels[0] = COLOR_IDLE
                return False, score  # game over

            # 2) Move stars and check collisions
            all_stars_off_screen = True
            
            for star in stars:
                star.update()
                
                # Check if this star is still on screen
                if not star.is_off_screen():
                    all_stars_off_screen = False
                else:
                    # Star went off screen - award points if not already dodged
                    if not star.dodged:
                        star.dodged = True
                        points = int(POINTS_PER_STAR_DODGED * multiplier)
                        score += points
                        # Update score display
                        score_label.text = str(score)
                        # Right-align score in upper right corner
                        time.sleep(0.001)
                        text_width = score_label.bounding_box[2]
                        score_label.x = SCREEN_WIDTH - text_width - 2
                
                # Check collision with ship (only if star is on screen)
                if not star.is_off_screen():
                    star_x = star.label.x
                    star_y = star.label.y
                    
                    ship_left = ship_tile.x
                    ship_right = ship_tile.x + ship_w
                    ship_top = ship_tile.y
                    ship_bottom = ship_tile.y + ship_h
                    
                    # Check if star overlaps with ship
                    if (ship_left <= star_x <= ship_right and 
                        ship_top <= star_y <= ship_bottom):
                        # Hit!
                        pixels[0] = COLOR_WRONG  # Red for game over
                        # Clean up stars from display
                        for s in stars:
                            game_group.remove(s.label)
                        time.sleep(0.4)
                        pixels[0] = COLOR_IDLE
                        return False, score  # game over
            
            # 3) Update NeoPixel color based on proximity to nearest star
            distance = get_closest_star_distance(stars, ship_x_center, ship_y_current)
            update_proximity_color(distance)

            # 4) If all stars passed below screen => level success
            if all_stars_off_screen:
                # Clean up stars from display
                for star in stars:
                    game_group.remove(star.label)
                
                # Award level completion bonus
                bonus = int(LEVEL_COMPLETION_BONUS * multiplier)
                score += bonus
                score_label.text = str(score)
                time.sleep(0.001)
                text_width = score_label.bounding_box[2]
                score_label.x = SCREEN_WIDTH - text_width - 2
                
                # flash success color briefly
                pixels[0] = COLOR_CORRECT  # Cyan
                time.sleep(0.3)
                pixels[0] = (0, 150, 0)  # Back to green for next level
                level_alive = False
                # small pause between levels
                time.sleep(0.3)

            time.sleep(0.03)

    # If we survive all levels
    pixels[0] = COLOR_IDLE
    return True, score


# ===========================================
#   Game Over / Win Screens
# ===========================================
def show_game_over(score):
    global high_score
    
    g = displayio.Group()
    display.root_group = g
    
    msg = label.Label(terminalio.FONT, text="GAME OVER", color=0xFFFFFF)
    msg.x = 38
    msg.y = 22
    g.append(msg)
    
    score_msg = label.Label(terminalio.FONT, text=f"Score: {score}", color=0xFFFFFF)
    score_msg.x = 35
    score_msg.y = 38
    g.append(score_msg)
    
    # Check for new high score
    if score > high_score:
        high_score = score
        hs_msg = label.Label(terminalio.FONT, text="NEW HIGH SCORE!", color=0xFFFFFF)
        hs_msg.x = 15
        hs_msg.y = 52
        g.append(hs_msg)
    
    pixels[0] = COLOR_WRONG
    time.sleep(2)
    pixels[0] = COLOR_IDLE

def show_game_win(score):
    global high_score
    
    g = displayio.Group()
    display.root_group = g
    
    msg = label.Label(terminalio.FONT, text="YOU WIN!", color=0xFFFFFF)
    msg.x = 38
    msg.y = 22
    g.append(msg)
    
    score_msg = label.Label(terminalio.FONT, text=f"Score: {score}", color=0xFFFFFF)
    score_msg.x = 35
    score_msg.y = 38
    g.append(score_msg)
    
    # Check for new high score
    if score > high_score:
        high_score = score
        hs_msg = label.Label(terminalio.FONT, text="NEW HIGH SCORE!", color=0xFFFFFF)
        hs_msg.x = 15
        hs_msg.y = 52
        g.append(hs_msg)
    
    pixels[0] = COLOR_WIN
    time.sleep(2)
    pixels[0] = COLOR_IDLE


# ===========================================
#   MAIN LOOP (restartable without power)
# ===========================================
first_run = True

while True:
    # 1) Splash (only on first power-up)
    if first_run:
        run_splash()
        first_run = False
    else:
        show_start_screen()

    # 2) Difficulty
    difficulty = select_difficulty()
    print("Difficulty:", difficulty)

    # 3) Calibration
    show_calibration_screen()
    baseline = calibrate_accelerometer()
    print("Baseline:", baseline)

    # 4) Play star-dodge game
    won, final_score = play_star_game(difficulty, baseline)

    # 5) End states
    if won:
        show_game_win(final_score)
    else:
        show_game_over(final_score)