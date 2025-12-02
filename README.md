# Space Navigator Game 🚀

An immersive tilt-controlled space dodging game built with CircuitPython for embedded systems. Navigate your ship through 10 increasingly challenging levels while avoiding falling stars using physical motion controls and compete for the highest score!
---

## 📖 Project Overview

**Space Navigator** is a handheld embedded gaming device inspired by 1990s-era handheld electronic games similar to **Bop It**. This project combines retro arcade gameplay with modern motion sensing technology, where players physically tilt the device to pilot a spaceship through increasingly difficult levels while dodging falling asteroids, with real-time visual feedback through an OLED display and RGB LED.

The game features a complete scoring system, three difficulty levels, and persistent high score tracking, creating an engaging and replayable experience in a compact, self-contained package.

---

## 🎮 How to Play the Game

### Game Objective
Survive all 10 levels by dodging falling stars (*) without getting hit. Maximize your score by successfully avoiding stars and completing levels. Each level increases the number of stars and their falling speed.

### Controls
- **Tilt Left/Right**: Move ship horizontally by tilting the device side to side
- **Tilt Forward/Backward**: Move ship vertically by tilting device forward/backward
- **Rotary Encoder**: Rotate to navigate through difficulty menu options
- **Push Button**: Press to select difficulty and start the game

### Gameplay Flow
1. **Startup**: Watch animated splash screen with starfield warp, rocket flyby, and title animation
2. **High Score**: View your current high score (if available)
3. **Difficulty Selection**: Rotate encoder to choose Easy, Medium, or Hard difficulty
4. **Calibration**: Hold device level while accelerometer calibrates (2 seconds)
5. **Play**: Tilt device to dodge falling stars while watching your score increase
6. **Level Progression**: Complete all 10 levels to win, or get hit and try again
7. **Results**: View final score and high score status

### Game Mechanics
- **Collision Detection**: Any contact between your ship and a star ends the game immediately
- **Movement Requirement**: Must move within 5 seconds of level start or face automatic game over
- **Real-Time Scoring**: Score displayed in upper right corner, updates as you dodge stars
- **Proximity Warning System**: NeoPixel LED provides visual feedback:
  - 🟢 **Green**: Safe (>30 pixels from nearest star)
  - 🟡 **Yellow**: Caution (20-30 pixels away)
  - 🟠 **Orange**: Danger! (<20 pixels away)
  - 🔴 **Red**: Game Over (collision detected)
  - 🔵 **Cyan**: Level Complete
  - 🟢 **Bright Green**: Victory (all levels complete)

### Scoring System

**Points Awarded:**
- **Star Dodged**: 10 points (base value per star that passes off-screen)
- **Level Complete**: 50 points bonus (base value for completing a level)

**Difficulty Multipliers:**
| Difficulty | Multiplier | Points/Star | Level Bonus | Max Score* |
|------------|------------|-------------|-------------|------------|
| **Easy** | 1.0x | 10 | 50 | ~970 pts |
| **Medium** | 1.5x | 15 | 75 | ~1,800 pts |
| **Hard** | 2.0x | 20 | 100 | ~2,700 pts |

*Maximum possible score if all stars are successfully dodged and all levels completed

**High Score Features:**
- Persistent tracking during power session
- Displayed on splash screen and restart screen
- "NEW HIGH SCORE!" celebration message
- Resets only on power cycle

### Difficulty Levels

| Difficulty | Stars per Level | Speed Range | Description |
|------------|----------------|-------------|-------------|
| **Easy** | 2-7 stars | 1.0-2.8 px/frame | Perfect for learning controls |
| **Medium** | 3-10 stars | 1.5-4.2 px/frame | Balanced challenge for most players |
| **Hard** | 4-13 stars | 2.0-5.6 px/frame | Expert mode for maximum points |

---

## 🔧 Components Used and Implementation

### Hardware Components

#### Core Processing
**XIAO ESP32 Microcontroller**
- **Function**: Central processor running CircuitPython
- **Implementation**: Manages I2C bus, GPIO pins, game logic, and display rendering
- **Features**: 
  - Built-in Wi-Fi/Bluetooth (unused in this project but available for future enhancements)
  - Compact form factor (21mm x 17.5mm)
  - 3.3V/5V compatible
- **Pins Used**: D1 (button), D2/D3 (encoder), D10 (NeoPixel), SCL/SDA (I2C)

#### Display
**SSD1306 OLED Display (128x64 pixels)**
- **Function**: Primary visual output for game graphics and UI
- **Implementation**: 
  - I2C communication at address 0x3C
  - Monochrome white-on-black display
  - Renders ship bitmap, falling stars, HUD elements (level and score)
  - Updates at ~30 FPS during gameplay
- **Display Layout**:
  - Top left: Level indicator (e.g., "L1", "L2")
  - Top right: Real-time score (right-aligned)
  - Center: Game play area with ship and stars
  - Full screen: Menu and splash screen animations

#### Motion Sensing
**ADXL345 3-Axis Accelerometer**
- **Function**: Detects device tilt for ship control
- **Implementation**:
  - I2C communication (shared bus with OLED)
  - Calibration system establishes baseline at startup
  - Reads X, Y, Z acceleration continuously during gameplay
  - Y-axis controls horizontal movement (left/right tilt)
  - X-axis controls vertical movement (forward/backward tilt)
- **Sensitivity**: Configurable via `SHIP_TILT_GAIN` and `SHIP_VERTICAL_GAIN` parameters
- **Calibration**: 20-sample averaging to compensate for device orientation

#### User Input
**Rotary Encoder with Integrated Push Button (SW1)**
- **Function**: Menu navigation and selection
- **Implementation**:
  - Connected to D2 and D3 for rotation detection
  - Quadrature encoding with 1ms debouncing
  - Used exclusively in menu system
  - Updates difficulty selection on rotation

**Standalone Push Button (SW2)**
- **Function**: Game start and selection confirmation
- **Implementation**:
  - Connected to D1 with internal pull-up resistor
  - Active LOW configuration
  - Software debouncing with 200ms delay
  - Used for splash screen progression and difficulty confirmation

#### Visual Feedback
**WS2812B NeoPixel RGB LED**
- **Function**: Proximity warning and game state indicator
- **Implementation**:
  - Connected to D10
  - Single addressable RGB LED
  - 40% brightness to conserve power
  - Color-coded feedback system:
    - Idle: Off (black)
    - Safe: Green (during gameplay when far from stars)
    - Caution: Yellow (getting closer to stars)
    - Danger: Orange (very close to stars)
    - Collision: Red (game over)
    - Success: Cyan (level complete)
    - Victory: Bright Green (game won)

#### Power Supply
**Battery Cell (BT1)**
- **Function**: Portable power source
- **Implementation**: 
  - Powers all components through XIAO ESP32's voltage regulator
  - Voltage input depends on battery choice (typically 3.7V LiPo or 3xAAA)
  - No additional voltage regulation needed due to ESP32's onboard regulator

### Software Architecture

#### Development Environment
- **Language**: CircuitPython
- **Platform**: CircuitPython 9.x compatible
- **Libraries**: Adafruit CircuitPython ecosystem

#### Key Software Components

**Display Management**
- `displayio` library for graphics rendering
- Group-based scene management (splash, menu, game, end screens)
- Bitmap creation for ship sprite (11x6 pixel triangle)
- Text label system for HUD elements
- Efficient screen updates with minimal flicker

**Game Engine**
- Object-oriented star system with `Star` class
- Real-time collision detection using bounding box overlap
- Frame-based animation at ~30 FPS (0.03s sleep)
- State machine for game flow (splash → menu → calibration → gameplay → results)
- Level progression system with 10 distinct levels

**Scoring System**
- Real-time point calculation with difficulty multipliers
- Per-star tracking to prevent double-counting
- Level completion bonuses
- High score persistence (during power session)
- Dynamic score display with right-alignment

**Motion Control**
- Calibrated accelerometer baseline
- Delta calculation from baseline for relative movement
- Gain-based sensitivity control
- Screen boundary clamping
- Separate horizontal and vertical movement ranges

**Visual Feedback System**
- Distance calculation to nearest star using Pythagorean theorem
- Tiered proximity thresholds (30px, 20px)
- Real-time NeoPixel color updates
- Game state color coding

#### Code Structure
```
code.py (main file)
├── Hardware Initialization (I2C, Display, Accelerometer, Inputs, NeoPixel)
├── Game Constants (difficulty settings, scoring, colors)
├── Utility Functions (display clearing)
├── Splash Screen Functions (animations, high score display)
├── Menu System (difficulty selection)
├── Calibration System (accelerometer baseline)
├── Game Objects (Star class, ship bitmap)
├── Game Logic (main play loop, collision detection, scoring)
├── End Screens (game over, victory, high score checking)
└── Main Loop (restartable game flow)

rotary_encoder.py (separate module)
└── RotaryEncoder class with debouncing
```

---

## 🎨 Enclosure Design

### Design Concept
The enclosure is designed as a **3D-printed triangular spaceship** that mirrors the player's ship sprite in the game UI, creating a cohesive thematic experience where the physical device matches the on-screen character. The shape is inspired by the **digital pet handheld games** that Chinese children played in the 2000s, which featured simple geometric shapes, front-facing displays, and minimal controls.

### Shape and Ergonomics
**Triangular Spaceship Form**
- **Design Philosophy**: The triangular shape serves several purposes:
  - **Visual Connection**: Matches the player's spaceship displayed during gameplay
  - **Ergonomic Function**: Pointed top and bigger bottom provides natural grip orientation and directionality
  - **Symbolic Form**: Triangle evokes speed, directionality, and aerospace design

- **Dimensions**: Compact handheld size optimized for single-hand or two-hand operation
  - Sized to fit comfortably in hand
  - Wide base for stability when placed on surfaces
  - Tapered top for intuitive orientation

### Material and Aesthetics
**Silky Blue Filament**
- **Material Choice**: PLA with silk finish
- **Color Symbolism**: 
  - **Blue**: Represents the vastness of space, evoking space exploration themes
  - **Silky Finish**: Creates subtle shimmer reminiscent of starlight and spacecraft hulls
  - **Professional Appearance**: Smooth, finished look appropriate for a polished project
- **Print Quality**: Smooth layers that minimize post-processing

### Component Layout
**Front Panel**
- **OLED Display Window**: Rectangular cutout at the front center for the 128x64 OLED screen
- **ADXL345 Accelerometer**: Positioned below the OLED display for motion sensing
- **Rotary Encoder**: Positioned for menu navigation (side or front placement)

**Front Panel**
- **Push Button**: Located at the top left for easy thumb access and does not interfere gameplay

**Bottom Panel**
- **USB-C Port**: Located at the bottom for charging and programming
- **NeoPixel LED**: Positioned at the bottom rather than front to reduce brightness intensity
  - **Design Rationale**: Front-mounted NeoPixel would be too bright and distracting during gameplay
  - Bottom placement provides ambient glow without overwhelming the OLED display
  - Creates subtle underglow effect when device is held or placed on surface

**Internal Layout**
- **Wire Management**: Organized routing to keep internal space clean
- **Assembly Method**: Two-part design (front/back shells) with snap-fit

### Design Advantages
1. **Thematic Consistency**: Device shape matches in-game ship sprite
2. **Intuitive Orientation**: Triangle points "up" like spacecraft heading
3. **Ergonomic Button Placement**: Top left button easily accessible during tilting
4. **Smart LED Positioning**: Bottom NeoPixel reduces eye strain during gameplay
5. **Space Aesthetic**: Blue color instantly communicates the space theme
6. **Practical Bottom Port**: USB-C at bottom allows charging while playing flat

---

## 📦 Software Requirements and Installation

### Dependencies
```python
# Core CircuitPython libraries (built-in)
import time
import board
import busio
import digitalio
import displayio
import terminalio
import random

# Adafruit Libraries (install via circup)
adafruit_display_text
i2cdisplaybus
adafruit_displayio_ssd1306
adafruit_adxl34x
neopixel

# Custom module (included with project)
rotary_encoder  # Must be in CIRCUITPY drive root
```

### Installation Steps

1. **Install CircuitPython on XIAO ESP32**
   - Download CircuitPython UF2 file from [circuitpython.org](https://circuitpython.org/)
   - Enter bootloader mode on XIAO ESP32 (press reset button twice quickly)
   - Drag UF2 file to BOOT drive that appears
   - CIRCUITPY drive will mount after installation

2. **Install Required Libraries**
   ```bash
   # Using circup (recommended method)
   pip install circup
   circup install adafruit_display_text
   circup install i2cdisplaybus
   circup install adafruit_displayio_ssd1306
   circup install adafruit_adxl34x
   circup install neopixel
   ```
   
   Or manually:
   - Download [Adafruit CircuitPython Library Bundle](https://circuitpython.org/libraries)
   - Copy required library folders to `CIRCUITPY/lib/`

3. **Copy Game Files to CIRCUITPY Drive**
   ```
   CIRCUITPY/
   ├── code.py              (main game file - auto-runs on boot)
   ├── rotary_encoder.py    (encoder library)
   └── lib/                 (Adafruit libraries folder)
       ├── adafruit_display_text/
       ├── i2cdisplaybus.mpy
       ├── adafruit_displayio_ssd1306.mpy
       ├── adafruit_adxl34x.mpy
       └── neopixel.mpy
   ```

4. **Connect Hardware** according to pin configuration (see Components section)

5. **Power On** - Game starts automatically and runs `code.py`!

### Pin Configuration Reference

| Component | Pin | Notes |
|-----------|-----|-------|
| OLED SCL | board.SCL | I2C Clock (shared) |
| OLED SDA | board.SDA | I2C Data (shared) |
| ADXL345 SCL | board.SCL | I2C Clock (shared with OLED) |
| ADXL345 SDA | board.SDA | I2C Data (shared with OLED) |
| Rotary Encoder A | board.D2 | Quadrature A signal |
| Rotary Encoder B | board.D3 | Quadrature B signal |
| Push Button | board.D1 | Active LOW with pull-up |
| NeoPixel Data | board.D10 | WS2812B control signal |

---

## 🛠️ Configuration and Tuning

### Gameplay Tuning Parameters

```python
# Ship Control Sensitivity
SHIP_TILT_GAIN = 12.0       # Horizontal movement sensitivity (higher = more sensitive)
SHIP_VERTICAL_GAIN = 8.0    # Vertical movement sensitivity
SHIP_VERTICAL_RANGE = 10    # Max vertical displacement in pixels

# Scoring System
POINTS_PER_STAR_DODGED = 10      # Base points per dodged star
LEVEL_COMPLETION_BONUS = 50      # Base bonus for completing a level
DIFFICULTY_MULTIPLIER = {
    "Easy": 1.0,     # 1x points
    "Medium": 1.5,   # 1.5x points
    "Hard": 2.0,     # 2x points
}

# Display Settings
SCREEN_WIDTH = 128
SCREEN_HEIGHT = 64

# Game Progression
LEVEL_COUNT = 10            # Total number of levels

# NeoPixel Settings
brightness = 0.4            # LED brightness (0.0-1.0)

# Calibration
samples = 20                # Number of calibration samples (higher = more stable)
```

### Custom Difficulty Curves

Modify star counts and speeds for each difficulty level:

```python
# Number of stars per level [L1, L2, L3, ... L10]
STAR_COUNTS = {
    "Easy":   [2, 3, 3, 4, 4, 5, 5, 6, 6, 7],
    "Medium": [3, 4, 5, 5, 6, 7, 7, 8, 9, 10],
    "Hard":   [4, 5, 6, 7, 8, 9, 10, 11, 12, 13],
}

# Star falling speed (pixels per frame)
LEVEL_SPEEDS = {
    "Easy":   [1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4, 2.6, 2.8],
    "Medium": [1.5, 1.8, 2.1, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.2],
    "Hard":   [2.0, 2.4, 2.8, 3.2, 3.6, 4.0, 4.4, 4.8, 5.2, 5.6],
}
```

### Proximity Warning Thresholds

Adjust when LED colors change based on star distance:

```python
def update_proximity_color(distance):
    if distance > 30:        # Safe zone
        pixels[0] = (0, 150, 0)      # Green
    elif distance > 20:      # Caution zone
        pixels[0] = (150, 150, 0)    # Yellow
    else:                    # Danger zone
        pixels[0] = (255, 50, 0)     # Orange
```

---

## 🐛 Troubleshooting

### Hardware Issues

**Display Not Working**
- Check I2C connections (SCL/SDA) - should be shared with accelerometer
- Verify I2C address is 0x3C (standard for SSD1306)
- Test with I2C scanner to confirm device is detected
- Ensure display is receiving power (3.3V or 5V depending on module)

**Accelerometer Not Responding**
- Verify I2C connections are secure
- Check that both OLED and ADXL345 are on same I2C bus
- Try different I2C addresses if using non-standard modules
- Run calibration multiple times if readings seem erratic

**Controls Not Responding**
- **Button**: Verify pull-up resistor is enabled (`Pull.UP`)
- **Encoder**: Check D2 and D3 connections, try swapping if direction is reversed
- **Debouncing**: If inputs are too sensitive, increase `debounce_ms` value

**NeoPixel Not Lighting**
- Verify D10 connection
- Check power supply - NeoPixels draw significant current
- Try increasing brightness value
- Ensure `auto_write=True` is set

### Software Issues

**Game Not Starting**
- Check serial console for error messages
- Verify all library files are in `/lib` folder
- Ensure `code.py` and `rotary_encoder.py` are in root directory
- Check CircuitPython version compatibility (9.x recommended)

**Ship Movement Issues**
- **Inverted Controls**: Swap sign of `dy` or `dx` calculations
- **Too Sensitive**: Lower `SHIP_TILT_GAIN` or `SHIP_VERTICAL_GAIN`
- **Not Sensitive Enough**: Increase gain values
- **Drifting**: Re-run calibration by restarting device

**Scoring Issues**
- **Score Not Updating**: Check that stars are being marked as dodged
- **Wrong Values**: Verify difficulty multiplier is being applied
- **Display Issues**: Ensure text_width calculation for right-alignment is working

### Performance Issues

**Slow Frame Rate**
- Reduce number of stars (edit `STAR_COUNTS`)
- Increase sleep time in game loop (currently 0.03s)
- Simplify display updates by reducing HUD elements

**Memory Errors**
- CircuitPython has limited RAM - avoid creating too many objects
- Reuse display groups instead of creating new ones
- Clear unused objects with `clear_group()` function

---

## 🏆 Gameplay Tips and Strategy

### For Beginners
1. **Start with Easy**: Learn the controls before attempting higher difficulties
2. **Hold Device Level**: Calibration sets your neutral position - start level
3. **Small Movements**: Gentle tilts are more controllable than large motions
4. **Watch the LED**: Use proximity warnings to anticipate danger
5. **Stay Centered**: Position ship in middle to have escape routes in all directions

### For High Scores
1. **Choose Hard Difficulty**: 2x multiplier maximizes point potential (2,700+ pts possible)
2. **Complete All Levels**: Level bonuses (100 pts on Hard) add up quickly
3. **Stay Calm in Late Levels**: Levels 8-10 have the most stars and highest speeds
4. **Practice Calibration**: Consistent neutral position improves control precision
5. **Use Both Axes**: Don't forget vertical movement (forward/backward tilt)

### Advanced Techniques
- **Predictive Dodging**: Watch star spawn patterns to plan movement paths
- **Edge Riding**: Use screen boundaries to limit needed movement directions
- **LED Scanning**: Peripheral vision on LED saves screen-watching time
- **Tilt Economy**: Minimal movement conserves reaction time for emergencies

### Score Milestones
- **500 pts**: Beginner achievement (Easy mode complete)
- **1,000 pts**: Intermediate player (Medium partial)
- **1,500 pts**: Advanced player (Medium complete)
- **2,000 pts**: Expert territory (Hard mode progression)
- **2,700 pts**: Perfect score (Hard mode, all stars dodged)

---

## 📚 Learning Outcomes

This project demonstrates key embedded systems concepts:

### Hardware Integration
- **I2C Communication**: Multiple devices on shared bus (OLED + accelerometer)
- **GPIO Management**: Digital inputs with pull-up resistors, debouncing techniques
- **PWM Control**: NeoPixel RGB LED control via timing-sensitive protocol
- **Sensor Interfacing**: Reading and interpreting 3-axis accelerometer data

### Software Engineering
- **Real-Time Systems**: Game loop with consistent frame timing (~30 FPS)
- **State Machine Design**: Multi-screen navigation (splash → menu → game → results)
- **Object-Oriented Programming**: Star class with encapsulated behavior
- **Memory Management**: Efficient use of limited RAM on microcontroller
- **Collision Detection**: Bounding box overlap algorithms

### Game Design
- **Difficulty Balancing**: Progressive challenge curves across 10 levels
- **Feedback Systems**: Multi-modal feedback (visual, LED, scoring)
- **Player Motivation**: High score system encourages replayability
- **User Experience**: Intuitive controls, clear visual hierarchy, satisfying feedback

### Embedded Best Practices
- **Power Efficiency**: Appropriate LED brightness, efficient display updates
- **Error Handling**: Graceful handling of sensor disconnection
- **Calibration**: Compensating for device orientation variations
- **Code Organization**: Modular functions, clear separation of concerns

---

## 🎨 Future Enhancements

### Hardware Additions
- **Speaker/Buzzer**: Add sound effects for collisions, level completion, and high scores
- **Rumble Motor**: Haptic feedback on collisions
- **Battery Management**: Add charging circuit and battery level indicator
- **Second NeoPixel**: Additional LED for more complex light patterns

### Software Features
- **Persistent High Scores**: Save to flash memory to survive power cycles
- **Sound System**: Retro beeps and boops using PWM audio
- **Power-Ups**: Temporary shields, speed boosts, or point multipliers
- **Boss Levels**: Special challenge levels every 5 stages
- **Achievement System**: Unlock badges for specific accomplishments
- **Time Attack Mode**: Score points based on completion speed

### Gameplay Variations
- **Endless Mode**: Survive as long as possible with continuously increasing difficulty
- **Two-Player Mode**: Wireless multiplayer via ESP32's WiFi/Bluetooth
- **Custom Levels**: User-designed star patterns
- **Different Ship Types**: Unlockable ships with varied hitboxes or speeds

### Technical Improvements
- **Better Graphics**: Use sprite sheets for animated ship and stars
- **Particle Effects**: Explosion effects on collision
- **Save System**: Store settings, preferences, and progress
- **Online Leaderboard**: Submit scores to cloud database

---

## 📝 License and Credits

This project is **open source** and available for educational use, modification, and distribution.

### Acknowledgments
- **CircuitPython Community**: For excellent documentation and libraries
- **Adafruit Industries**: For hardware support and CircuitPython ecosystem
- **1990s Handheld Electronic Games**: Gameplay inspiration from devices like Bop It
- **2000s Digital Pet Games**: Enclosure design inspiration from classic Chinese handheld games

### Libraries Used
- `adafruit_displayio_ssd1306`: OLED display driver
- `adafruit_adxl34x`: Accelerometer interface
- `neopixel`: RGB LED control
- CircuitPython core libraries

---

## 📧 Support and Resources

### Documentation
- **CircuitPython Docs**: [docs.circuitpython.org](https://docs.circuitpython.org/)
- **Adafruit Learn**: [learn.adafruit.com](https://learn.adafruit.com/)
- **XIAO ESP32 Guide**: [wiki.seeedstudio.com](https://wiki.seeedstudio.com/)

### Component Datasheets
- **ADXL345**: 3-axis accelerometer specifications
- **SSD1306**: OLED display controller documentation
- **WS2812B**: NeoPixel LED timing and protocol

### Getting Help
- Check serial console output for error messages
- Verify all connections match pin configuration
- Test components individually before integration
- Consult CircuitPython forums for troubleshooting

---

**Enjoy playing Space Navigator! May your reflexes be swift, your tilts be true, and your scores be astronomical! 🚀✨🏆**

*Inspired by the kinetic fun of 1990s handheld games like Bop It, with design homage to 2000s Chinese digital pet devices.*