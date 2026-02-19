# .github/copilot-instructions.md
# ─────────────────────────────────────────────────────────────
# GitHub Copilot Instructions – Waveshare 7.5" B/W e-Paper
# Panel: 075BN-T7-D2 (800×480, V2), e-Paper HAT, Raspberry Pi 5
# ─────────────────────────────────────────────────────────────

## Project Goal
Build a Python demo that initialises the Waveshare 7.5-inch black/white
e-Paper display (V2, 800×480) connected via the Waveshare e-Paper Driver HAT
to a Raspberry Pi 5, draws several test patterns (checkerboard, text, shapes,
gradient), and puts the display to sleep afterward.

---

## Hardware Summary
| Item            | Detail                                               |
|-----------------|------------------------------------------------------|
| Panel           | Waveshare 7.5" B/W e-Paper V2 (sticker: 075BN-T7-D2)|
| Resolution      | 800 × 480 pixels, 2-grey (black & white)            |
| Interface       | SPI (mode 0, CPOL=0, CPHA=0)                        |
| HAT             | Waveshare e-Paper Driver HAT (directly on 40-pin)   |
| Host            | Raspberry Pi 5 (Bookworm 64-bit)                     |
| Driver IC       | UC8179 / GD7965                                      |
| Refresh time    | ~5 s (full), ~0.4 s (partial), ~1.2 s (fast)        |
| Pixel encoding  | 1 bit per pixel; 0 = black, 1 = white                |

### Pin Mapping (HAT → RPi 5 BCM)
| HAT signal | BCM GPIO | Board pin |
|------------|----------|-----------|
| VCC        | 3.3 V    | 1         |
| GND        | GND      | 6         |
| DIN (MOSI) | 10       | 19        |
| CLK (SCLK) | 11       | 23        |
| CS  (CE0)  | 8        | 24        |
| DC         | 25       | 22        |
| RST        | 17       | 11        |
| BUSY       | 24       | 18        |
| PWR        | 18       | 12        |

---

## Prerequisites (run once on the Pi)
```bash
# 1. Enable SPI
sudo raspi-config            # Interfacing Options → SPI → Yes
sudo reboot

# 2. Verify SPI is free
ls /dev/spi*                 # expect /dev/spidev0.0 and /dev/spidev0.1

# 3. Install lg library (required on Bookworm / RPi 5)
wget https://github.com/joan2937/lg/archive/master.zip
unzip master.zip && cd lg-master
make && sudo make install
cd ..

# 4. Install Python dependencies
sudo apt-get update
sudo apt-get install -y python3-pip python3-pil python3-numpy python3-gpiozero
sudo pip3 install spidev --break-system-packages

# 5. Clone the official Waveshare e-Paper library
cd ~
git clone https://github.com/waveshare/e-Paper.git
```

---

## Project Structure
```
epaper-demo/
├── .github/
│   └── copilot-instructions.md   ← this file
├── README.md
├── requirements.txt              ← Pillow, spidev, gpiozero, numpy
├── lib/
│   └── waveshare_epd/            ← symlink or copy from
│       │                            ~/e-Paper/RaspberryPi_JetsonNano/python/lib/waveshare_epd
│       ├── __init__.py
│       ├── epd7in5_V2.py         ← THE driver to use (V2, 800×480, B/W)
│       └── epdconfig.py          ← low-level SPI / GPIO config
├── assets/
│   └── sample.bmp                ← optional 800×480 1-bit BMP test image
└── demo.py                       ← main demo entry point
```

---

## Coding Rules for Copilot

### Language & Runtime
- Use **Python 3.11+** (Bookworm default).
- Target module: `waveshare_epd.epd7in5_V2`  (always V2 for this panel).
- All image manipulation via **Pillow** (`PIL.Image`, `PIL.ImageDraw`, `PIL.ImageFont`).

### Display Driver Usage Pattern
```python
from waveshare_epd import epd7in5_V2 as epd_driver
from PIL import Image, ImageDraw, ImageFont
import time

EPD_WIDTH  = 800
EPD_HEIGHT = 480

epd = epd_driver.EPD()

# ── Initialise ──────────────────────
epd.init()           # full-refresh init
epd.Clear()          # clear to white
time.sleep(1)

# ── Draw onto a PIL image ───────────
image = Image.new('1', (EPD_WIDTH, EPD_HEIGHT), 255)  # '1' = 1-bit; 255 = white
draw  = ImageDraw.Draw(image)

# ... draw shapes, text, patterns ...

# ── Send to display ─────────────────
epd.display(epd.getbuffer(image))
time.sleep(2)

# ── Partial refresh example ─────────
epd.init_Part()                       # switch to partial-refresh mode
# modify `image`, then:
epd.displayPart(epd.getbuffer(image))
time.sleep(2)

# ── Fast refresh example ────────────
epd.init_Fast()                       # switch to fast-refresh mode
# modify `image`, then:
epd.display_Fast(epd.getbuffer(image))
time.sleep(2)

# ── Sleep ───────────────────────────
epd.sleep()          # ALWAYS sleep/power-off when done
```

### Demo Content (implement in demo.py)
Create at least the following test screens, each separated by a 3-second pause:

1. **Full white clear** – `epd.Clear()`
2. **Checkerboard** – 40×40 px squares alternating black/white.
3. **Text card** – display device info:
   - "Waveshare 7.5 inch e-Paper V2"
   - "800 × 480 px   B/W"
   - "Panel: 075BN-T7-D2"
   - "Host: Raspberry Pi 5"
   - Current date/time via `datetime.now()`
4. **Geometric shapes** – rectangles, circles, lines, filled and outlined.
5. **Horizontal gradient** – dithered 1-bit gradient from black (left) to white (right).
6. **Partial refresh demo** – update only a small region (e.g., clock) without full flicker.
7. **Clean-up** – full clear, then `epd.sleep()`.

### Fonts
- Prefer built-in `ImageFont.load_default()` or system fonts:
  ```python
  font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
  font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
  ```
- Wrap font loading in try/except and fall back to `ImageFont.load_default()`.

### Error Handling
- Wrap the entire demo in `try / except KeyboardInterrupt / except Exception`
  with a `finally` block that always calls:
  ```python
  epd_driver.epdconfig.module_exit(cleanup=True)
  ```
  to release GPIO resources even on crash.

### Code Style
- PEP 8. Type hints on function signatures.
- Docstrings for every function.
- No hard-coded magic numbers for width/height — use `EPD_WIDTH` and `EPD_HEIGHT` constants.
- Keep `demo.py` runnable as `python3 demo.py` without arguments.

---

## Important e-Paper Precautions (embed as comments in demo.py)
- Do NOT leave the display powered on without sleeping. Always call `epd.sleep()`.
- After several partial refreshes, perform a full refresh to clear ghosting.
- Minimum recommended refresh interval: 180 seconds for production use.
- Refresh at least once every 24 hours if the display is in continuous use.
- Operating temperature: 0–50 °C.

---

## Build / Run
```bash
cd ~/epaper-demo

# Option A — run directly
python3 demo.py

# Option B — if using the C demo from Waveshare
cd ~/e-Paper/RaspberryPi_JetsonNano/c
sudo make clean
sudo make -j4 EPD=epd7in5V2
sudo ./epd
```

---

## Testing Checklist
- [ ] SPI enabled (`ls /dev/spi*` shows spidev0.0)
- [ ] HAT seated correctly on 40-pin header
- [ ] `python3 -c "from waveshare_epd import epd7in5_V2"` imports without error
- [ ] `demo.py` runs end-to-end and display shows all test screens
- [ ] Display enters sleep mode after demo (verify near-zero current draw)

---

## References
- Waveshare Wiki: https://www.waveshare.com/wiki/7.5inch_e-Paper_HAT_Manual
- Waveshare GitHub: https://github.com/waveshare/e-Paper
- Driver: `epd7in5_V2.py` in `RaspberryPi_JetsonNano/python/lib/waveshare_epd/`
- lg library: https://github.com/joan2937/lg
