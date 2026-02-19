# Waveshare 7.5" e-Paper Demo for Raspberry Pi 5

Python demo for the Waveshare 7.5-inch black/white e-Paper display (V2, 800×480) connected via the Waveshare e-Paper Driver HAT to a Raspberry Pi 5.

## Hardware

- **Panel**: Waveshare 7.5" B/W e-Paper V2 (075BN-T7-D2)
- **Resolution**: 800 × 480 pixels, 2-grey (black & white)
- **Interface**: SPI (mode 0)
- **HAT**: Waveshare e-Paper Driver HAT
- **Host**: Raspberry Pi 5 (Bookworm 64-bit)
- **Driver IC**: UC8179 / GD7965

## Prerequisites (on Raspberry Pi)

### 1. Enable SPI
```bash
sudo raspi-config
# Navigate to: Interfacing Options → SPI → Yes
sudo reboot
```

Verify SPI is available:
```bash
ls /dev/spi*
# Should show: /dev/spidev0.0 and /dev/spidev0.1
```

### 2. Install Python dependencies and lgpio library

**Raspberry Pi 5 / Bookworm**: Use the system lgpio package instead of compiling from source:

```bash
sudo apt-get update
sudo apt-get install -y python3-lgpio python3-pip python3-pil python3-numpy python3-gpiozero

# Verify lgpio is installed
python3 -c "import lgpio; print('lgpio imported successfully')"
```

**Older Raspberry Pi models**: If you need to compile lg from source:
```bash
wget https://github.com/joan2937/lg/archive/master.zip
unzip master.zip && cd lg-master

# Patch Makefile for GCC 14+
sed -i 's/^CFLAGS\s*=.*/CFLAGS = -O3 -Wall -pthread -fpic -Wno-incompatible-pointer-types/' Makefile
make
sudo make install
cd ..
```

```bash
# Install spidev for SPI communication
sudo pip3 install spidev --break-system-packages
```

### 4. Clone Waveshare e-Paper library
```bash
cd ~
git clone https://github.com/waveshare/e-Paper.git
```

### 5. Set up the project
Transfer this project to your Raspberry Pi, then create a symlink to the Waveshare library:

```bash
cd ~/waveshare_pi5_eInk_test
mkdir -p lib
ln -s ~/e-Paper/RaspberryPi_JetsonNano/python/lib/waveshare_epd lib/waveshare_epd
```

Alternatively, copy the library:
```bash
cd ~/waveshare_pi5_eInk_test
mkdir -p lib
cp -r ~/e-Paper/RaspberryPi_JetsonNano/python/lib/waveshare_epd lib/
```

### 6. Install Python packages
```bash
cd ~/waveshare_pi5_eInk_test
pip3 install -r requirements.txt --break-system-packages
```

## Running the Demo

```bash
cd ~/waveshare_pi5_eInk_test
python3 demo.py
```

The demo will display several test patterns:
1. Full white clear
2. Checkerboard pattern
3. Text card with device information
4. Geometric shapes
5. Horizontal dithered gradient
6. Partial refresh demonstration
7. Final clear and sleep

## Important Precautions

⚠️ **Always call `epd.sleep()` when done** to avoid damaging the display.

- Do NOT leave the display powered on without sleeping
- After several partial refreshes, perform a full refresh to clear ghosting
- Minimum recommended refresh interval: 180 seconds for production use
- Refresh at least once every 24 hours if in continuous use
- Operating temperature: 0–50 °C

## Project Structure

```
waveshare_pi5_eInk_test/
├── .github/
│   └── copilot-instructions.md
├── README.md
├── requirements.txt
├── lib/
│   └── waveshare_epd/          ← symlink to Waveshare library
│       ├── __init__.py
│       ├── epd7in5_V2.py       ← V2 driver (800×480, B/W)
│       └── epdconfig.py
├── assets/
│   └── (optional test images)
└── demo.py                     ← main demo script
```

## Testing Checklist

- [ ] SPI enabled (`ls /dev/spi*` shows spidev0.0)
- [ ] HAT seated correctly on 40-pin header
- [ ] lg library installed
- [ ] Python dependencies installed
- [ ] Waveshare library linked/copied to `lib/waveshare_epd`
- [ ] `python3 -c "from waveshare_epd import epd7in5_V2"` imports without error
- [ ] `demo.py` runs end-to-end and display shows all test screens
- [ ] Display enters sleep mode after demo

## References

- [Waveshare 7.5" e-Paper HAT Manual](https://www.waveshare.com/wiki/7.5inch_e-Paper_HAT_Manual)
- [Waveshare GitHub Repository](https://github.com/waveshare/e-Paper)
- [lg library](https://github.com/joan2937/lg)

## Development Notes

This project is developed on Windows and deployed to Raspberry Pi 5 over the network.
