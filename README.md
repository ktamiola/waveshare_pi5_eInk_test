# Waveshare 7.5" e-Paper Demo for Raspberry Pi 5

Python demo for the Waveshare 7.5-inch black/white e-Paper display (V2, 800×480) connected via the Waveshare e-Paper Driver HAT to a Raspberry Pi 5.

Supports both **Raspberry Pi OS (Bookworm)** and **Ubuntu 24.04+** on Raspberry Pi 5.

## Quick Start for Ubuntu

If you're running Ubuntu on Raspberry Pi 5 (like Ubuntu 24.04 with kernel 6.17+), you can use the automated setup script:

```bash
cd ~/waveshare_pi5_eInk_test
sudo bash setup_ubuntu.sh
```

Or, follow the manual steps below:

```bash
# 1. Enable SPI
echo "dtparam=spi=on" | sudo tee -a /boot/firmware/config.txt
sudo reboot

# 2. Install dependencies (use rpi-lgpio for Pi 5 compatibility)
sudo apt-get update
sudo apt-get install -y python3-pip python3-pil python3-numpy python3-gpiozero python3-dev git
sudo pip3 install rpi-lgpio spidev --break-system-packages

# 3. Set up GPIO permissions
sudo usermod -a -G dialout,gpio $USER
getent group gpio || sudo groupadd -f --system gpio
echo 'SUBSYSTEM=="gpio", KERNEL=="gpiochip*", GROUP="gpio", MODE="0660"' | sudo tee /etc/udev/rules.d/90-gpio.rules
echo 'SUBSYSTEM=="spidev", GROUP="dialout", MODE="0660"' | sudo tee -a /etc/udev/rules.d/90-gpio.rules
sudo udevadm control --reload-rules && sudo udevadm trigger

# 4. Clone Waveshare library and link it
cd ~
git clone https://github.com/waveshare/e-Paper.git
cd ~/waveshare_pi5_eInk_test
mkdir -p lib
ln -s ~/e-Paper/RaspberryPi_JetsonNano/python/lib/waveshare_epd lib/waveshare_epd

# 5. Reboot to apply group changes
sudo reboot

# 6. Run the demo
cd ~/waveshare_pi5_eInk_test
sudo python3 demo.py
```

## Hardware

- **Panel**: Waveshare 7.5" B/W e-Paper V2 (075BN-T7-D2)
- **Resolution**: 800 × 480 pixels, 2-grey (black & white)
- **Interface**: SPI (mode 0)
- **HAT**: Waveshare e-Paper Driver HAT
- **Host**: Raspberry Pi 5 (Ubuntu 24.04+ or Raspberry Pi OS Bookworm)
- **Driver IC**: UC8179 / GD7965

## Prerequisites (on Raspberry Pi)

> **Note**: These instructions cover both **Raspberry Pi OS (Bookworm)** and **Ubuntu 24.04+** on Raspberry Pi 5. Ubuntu-specific notes are marked with 🐧.

### 1. Enable SPI

**Raspberry Pi OS:**
```bash
sudo raspi-config
# Navigate to: Interfacing Options → SPI → Yes
sudo reboot
```

**🐧 Ubuntu:**
```bash
# Check if SPI is enabled
ls -l /boot/firmware/config.txt 2>/dev/null || ls -l /boot/config.txt

# Edit the config file (location varies)
sudo nano /boot/firmware/config.txt  # Ubuntu 24.04+
# OR
sudo nano /boot/config.txt           # Older Ubuntu

# Ensure these lines are present and uncommented:
# dtparam=spi=on

# Save and reboot
sudo reboot
```

Verify SPI is available (both OS):
```bash
ls /dev/spi*
# Should show: /dev/spidev0.0 and /dev/spidev0.1
```

### 2. Install Python dependencies and GPIO library

**Raspberry Pi OS (Bookworm):**

```bash
sudo apt-get update
sudo apt-get install -y python3-lgpio python3-pip python3-pil python3-numpy python3-gpiozero

# Install spidev for SPI communication
sudo pip3 install spidev --break-system-packages

# Verify lgpio is working
python3 -c "import lgpio; print('lgpio imported successfully')"
```

**🐧 Ubuntu 24.04+ (Recommended: Use rpi-lgpio):**

On Ubuntu, use `rpi-lgpio` - a drop-in replacement for RPi.GPIO with Pi 5 support:

```bash
sudo apt-get update
sudo apt-get install -y python3-pip python3-pil python3-numpy python3-gpiozero python3-dev

# Install rpi-lgpio (RPi.GPIO compatible, works on Pi 5)
sudo pip3 install rpi-lgpio --break-system-packages

# Install spidev
sudo pip3 install spidev --break-system-packages

# Add your user to dialout and gpio groups (IMPORTANT for Ubuntu)
sudo usermod -a -G dialout,gpio $USER

# Check if groups exist and create if needed
getent group gpio || sudo groupadd -f --system gpio

# Set permissions for GPIO and SPI devices
sudo chown root:gpio /dev/gpiochip*
sudo chmod g+rw /dev/gpiochip*
sudo chown root:dialout /dev/spidev*
sudo chmod g+rw /dev/spidev*

# Make permissions persistent (create udev rule)
echo 'SUBSYSTEM=="gpio", KERNEL=="gpiochip*", GROUP="gpio", MODE="0660"' | sudo tee /etc/udev/rules.d/90-gpio.rules
echo 'SUBSYSTEM=="spidev", GROUP="dialout", MODE="0660"' | sudo tee -a /etc/udev/rules.d/90-gpio.rules

# Reload udev rules
sudo udevadm control --reload-rules
sudo udevadm trigger

# Log out and back in for group changes to take effect
# Or reboot:
sudo reboot
```

After reboot, verify:
```bash
groups | grep -E 'gpio|dialout'  # Should show both groups
python3 -c "import RPi.GPIO; print('rpi-lgpio imported successfully')"
```

**If you get GPIO errors even with sudo** (Raspberry Pi OS only):

```bash
# Remove and reinstall lgpio
sudo apt-get remove -y python3-lgpio
sudo apt-get install -y python3-lgpio

# Check GPIO chip access
ls -l /dev/gpiochip*

# Verify the current user has GPIO access
groups | grep gpio || echo "User not in gpio group"

# Add user to gpio group if needed (then logout/login or reboot)
sudo usermod -a -G gpio $USER
```

**Alternative solutions if lgpio fails:**

**Option A: Compile pigpio from source** (Bookworm doesn't have pigpio in repos):

```bash
# Download and compile pigpio
cd ~
wget https://github.com/joan2937/pigpio/archive/master.zip
unzip master.zip
cd pigpio-master
make
sudo make install
cd ..

# Install Python bindings
sudo pip3 install pigpio --break-system-packages

# Start pigpio daemon
sudo pigpiod

# Make it start on boot
sudo systemctl enable pigpiod 2>/dev/null || echo "Add to rc.local instead"

# Run demo with pigpio
sudo GPIOZERO_PIN_FACTORY=pigpio python3 demo.py
```

**Option B: Use rpi-lgpio (recommended for Pi 5)**:

```bash
# Install rpi-lgpio - drop-in replacement for RPi.GPIO with Pi 5 support
sudo pip3 install rpi-lgpio --break-system-packages

# gpiozero will automatically use it via RPi.GPIO compatibility layer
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
├── diagnose_gpio.py            ← GPIO diagnostics tool
└── setup_ubuntu.sh             ← automated setup for Ubuntu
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

**🐧 For Ubuntu users**: Use rpi-lgpio (most reliable on Pi 5):
```bash
# Install rpi-lgpio (drop-in RPi.GPIO replacement with Pi 5 support)
sudo pip3 install rpi-lgpio --break-system-packages

# Ensure user is in correct groups
sudo usermod -a -G dialout,gpio $USER

# Set up udev rules for persistent permissions
echo 'SUBSYSTEM=="gpio", KERNEL=="gpiochip*", GROUP="gpio", MODE="0660"' | sudo tee /etc/udev/rules.d/90-gpio.rules
echo 'SUBSYSTEM=="spidev", GROUP="dialout", MODE="0660"' | sudo tee -a /etc/udev/rules.d/90-gpio.rules
sudo udevadm control --reload-rules && sudo udevadm trigger

# Reboot
sudo reboot

# After reboot, run demo (may still need sudo on first run)
sudo python3 demo.py
```

**For Raspberry Pi OS users**:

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

3. **Try compiling and using pigpio instead:**
   ```bash
   # Download and compile pigpio (not in Bookworm repos)
   cd ~
   wget https://github.com/joan2937/pigpio/archive/master.zip
   unzip master.zip
   cd pigpio-master
   make
   sudo make install
   
   # Install Python bindings
   sudo pip3 install pigpio --break-system-packages
   
   # Start daemon and run demo
   sudo pigpiod
   sudo GPIOZERO_PIN_FACTORY=pigpio python3 ~/waveshare_pi5_eInk_test/demo.py
   ```

4. **Or try rpi-lgpio (recommended for Pi 5):**
   ```bash
   sudo pip3 install rpi-lgpio --break-system-packages
   # gpiozero will auto-detect and use it
   sudo python3 demo.py
   ```

5. **Check kernel version:**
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

This project is developed on macOS/Windows and deployed to Raspberry Pi 5 over the network.

Tested on:
- Raspberry Pi OS Bookworm (64-bit)
- Ubuntu 24.04 LTS for Raspberry Pi (kernel 6.17+)

**Ubuntu note**: Use `rpi-lgpio` instead of the standard RPi.GPIO library. It's a drop-in replacement with Raspberry Pi 5 support.
