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

**Raspberry Pi 5 / Bookworm**: Install required packages:

```bash
sudo apt-get update
sudo apt-get install -y python3-lgpio python3-pip python3-pil python3-numpy python3-gpiozero

# Install spidev for SPI communication
sudo pip3 install spidev --break-system-packages

# Verify lgpio is working
python3 -c "import lgpio; print('lgpio imported successfully')"
```

**If you get GPIO errors even with sudo**, the lgpio library may need reinstallation:

```bash
# Remove and reinstall lgpio
sudo apt-get remove -y python3-lgpio
sudo apt-get install -y python3-lgpio

# Check GPIO chip access
ls -l /dev/gpiochip*

# Verify the current user has GPIO access
groups | grep gpio || echo "User not in gpio group"

# Add user to gpio group if needed (then reboot)
sudo usermod -a -G gpio $USER
```

**Alternative: Use pigpio** (if lgpio continues to fail):

```bash
# Install pigpio daemon
sudo apt-get install -y pigpio python3-pigpio

# Enable and start pigpiod service
sudo systemctl enable pigpiod
sudo systemctl start pigpiod

# Set gpiozero to use pigpio
export GPIOZERO_PIN_FACTORY=pigpio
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

⚠️ **Important**: The demo requires root privileges to access GPIO pins.

```bash
cd ~/waveshare_pi5_eInk_test
sudo python3 demo.py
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
├── demo.py                     ← main demo script
└── diagnose_gpio.py            ← GPIO diagnostics tool
```

## Testing Checklist

- [ ] SPI enabled (`ls /dev/spi*` shows spidev0.0)
- [ ] GPIO chips accessible (`ls -l /dev/gpiochip*` shows devices)
- [ ] HAT seated correctly on 40-pin header
- [ ] lgpio library installed and working
- [ ] Python dependencies installed
- [ ] Waveshare library linked/copied to `lib/waveshare_epd`
- [ ] `python3 -c "from waveshare_epd import epd7in5_V2"` imports without error (may need sudo)
- [ ] `demo.py` runs end-to-end and display shows all test screens
- [ ] Display enters sleep mode after demo

## Troubleshooting

### Quick Diagnosis

Run the diagnostic script to identify configuration issues:

```bash
cd ~/waveshare_pi5_eInk_test
sudo python3 diagnose_gpio.py
```

This will check SPI, GPIO chips, Python packages, and pin factories, then provide specific recommendations.

### GPIO Errors ("BadPinFactory" or "can not open gpiochip")

If you see errors like "Unable to load any default pin factory" even with sudo:

1. **Check if GPIO chip devices exist:**
   ```bash
   ls -l /dev/gpiochip*
   ```
   Should show `/dev/gpiochip0` and possibly `/dev/gpiochip4`.

2. **Reinstall lgpio:**
   ```bash
   sudo apt-get remove -y python3-lgpio
   sudo apt-get install -y python3-lgpio
   ```

3. **Try running with pigpio instead:**
   ```bash
   # Install and start pigpio daemon
   sudo apt-get install -y pigpio python3-pigpio
   sudo systemctl enable pigpiod
   sudo systemctl start pigpiod
   
   # Run demo with pigpio
   sudo GPIOZERO_PIN_FACTORY=pigpio python3 demo.py
   ```

4. **Check kernel version:**
   ```bash
   uname -r
   ```
   Should be 6.1 or higher for Pi 5. Update if needed:
   ```bash
   sudo apt-get update
   sudo apt-get full-upgrade
   sudo reboot
   ```

### SPI Not Working

If SPI devices don't appear:
```bash
sudo raspi-config
# Interface Options → SPI → Enable
sudo reboot
```

### Import Errors

If you get "No module named 'waveshare_epd'":
```bash
cd ~/waveshare_pi5_eInk_test
ls -l lib/waveshare_epd/epd7in5_V2.py
```
If the file doesn't exist, re-create the symlink or copy the library.

## References

- [Waveshare 7.5" e-Paper HAT Manual](https://www.waveshare.com/wiki/7.5inch_e-Paper_HAT_Manual)
- [Waveshare GitHub Repository](https://github.com/waveshare/e-Paper)
- [lg library](https://github.com/joan2937/lg)

## Development Notes

This project is developed on Windows and deployed to Raspberry Pi 5 over the network.
