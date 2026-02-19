#!/usr/bin/env python3
"""
GPIO Diagnostics for Waveshare e-Paper Display
Checks system configuration to identify GPIO-related issues.
"""

import sys
import os
import subprocess

print("=" * 70)
print("Waveshare e-Paper GPIO Diagnostics")
print("=" * 70 + "\n")

# Check 1: Running as root
print("1. Checking user privileges...")
is_root = os.geteuid() == 0
print(f"   Running as root: {'Yes' if is_root else 'No (consider using sudo)'}")
print()

# Check 2: SPI devices
print("2. Checking SPI devices...")
try:
    spi_devices = subprocess.check_output("ls /dev/spi* 2>/dev/null || echo 'None'", 
                                          shell=True, text=True).strip()
    print(f"   SPI devices: {spi_devices}")
    if "spidev0.0" not in spi_devices:
        print("   ⚠️  WARNING: /dev/spidev0.0 not found - enable SPI in raspi-config")
except Exception as e:
    print(f"   Error: {e}")
print()

# Check 3: GPIO chip devices
print("3. Checking GPIO chip devices...")
try:
    gpio_chips = subprocess.check_output("ls -l /dev/gpiochip* 2>/dev/null || echo 'None'", 
                                         shell=True, text=True).strip()
    print(f"   {gpio_chips}")
    if "gpiochip" not in gpio_chips:
        print("   ⚠️  ERROR: No GPIO chip devices found - kernel issue?")
except Exception as e:
    print(f"   Error: {e}")
print()

# Check 4: Python packages
print("4. Checking Python packages...")
packages = ['lgpio', 'gpiozero', 'spidev', 'PIL', 'numpy']
for pkg in packages:
    try:
        __import__(pkg)
        print(f"   ✓ {pkg} installed")
    except ImportError:
        print(f"   ✗ {pkg} NOT installed")
print()

# Check 5: gpiozero pin factories
print("5. Checking gpiozero pin factories...")
try:
    import gpiozero
    from gpiozero.pins.lgpio import LGPIOFactory
    from gpiozero.pins.native import NativeFactory
    
    print(f"   gpiozero version: {gpiozero.__version__}")
    
    # Try lgpio
    print("   Testing lgpio factory...")
    try:
        factory = LGPIOFactory()
        print("   ✓ lgpio factory works")
        factory.close()
    except Exception as e:
        print(f"   ✗ lgpio factory failed: {e}")
    
    # Try native
    print("   Testing native factory...")
    try:
        factory = NativeFactory()
        print("   ✓ native factory works")
        factory.close()
    except Exception as e:
        print(f"   ✗ native factory failed: {e}")
        
except Exception as e:
    print(f"   Error: {e}")
print()

# Check 6: Try importing waveshare driver
print("6. Checking Waveshare e-Paper driver...")
sys.path.insert(0, './lib')
try:
    from waveshare_epd import epd7in5_V2
    print("   ✓ Waveshare epd7in5_V2 driver imported successfully")
except Exception as e:
    print(f"   ✗ Failed to import driver: {type(e).__name__}: {e}")
print()

# Check 7: System info
print("7. System information...")
try:
    kernel = subprocess.check_output("uname -r", shell=True, text=True).strip()
    print(f"   Kernel: {kernel}")
    
    model = subprocess.check_output("cat /proc/device-tree/model 2>/dev/null || echo 'Unknown'", 
                                    shell=True, text=True).strip()
    print(f"   Model: {model}")
    
    # Detect OS
    os_info = subprocess.check_output("cat /etc/os-release | grep '^NAME=' | cut -d= -f2", 
                                      shell=True, text=True).strip().strip('"')
    print(f"   OS: {os_info}")
    is_ubuntu = "ubuntu" in os_info.lower()
    print(f"   Detected Ubuntu: {is_ubuntu}")
except Exception as e:
    print(f"   Error: {e}")
    is_ubuntu = False
print()

# Recommendations
print("=" * 70)
print("RECOMMENDATIONS")
print("=" * 70)
print()

# Recommendations
print("=" * 70)
print("RECOMMENDATIONS")
print("=" * 70)
print()

if is_ubuntu:
    print("🐧 UBUNTU DETECTED - Use rpi-lgpio (RPi.GPIO compatible with Pi 5 support)")
    print()
    print("• Install rpi-lgpio:")
    print("  sudo pip3 install rpi-lgpio --break-system-packages")
    print()
    print("• Set up GPIO permissions:")
    print("  sudo usermod -a -G dialout,gpio $USER")
    print("  getent group gpio || sudo groupadd -f --system gpio")
    print("  echo 'SUBSYSTEM==\"gpio\", KERNEL==\"gpiochip*\", GROUP=\"gpio\", MODE=\"0660\"' | sudo tee /etc/udev/rules.d/90-gpio.rules")
    print("  echo 'SUBSYSTEM==\"spidev\", GROUP=\"dialout\", MODE=\"0660\"' | sudo tee -a /etc/udev/rules.d/90-gpio.rules")
    print("  sudo udevadm control --reload-rules && sudo udevadm trigger")
    print("  sudo reboot")
    print()

if not is_root:
    print("• Run this script with sudo to access GPIO devices:")
    print("  sudo python3 diagnose_gpio.py")
    print()

if "spidev0.0" not in spi_devices:
    print("• Enable SPI interface:")
    if is_ubuntu:
        print("  echo 'dtparam=spi=on' | sudo tee -a /boot/firmware/config.txt")
    else:
        print("  sudo raspi-config → Interface Options → SPI → Enable")
    print("  sudo reboot")
    print()

if not is_ubuntu and "lgpio" not in sys.modules:
    print("• Install lgpio (Raspberry Pi OS):")
    print("  sudo apt-get install -y python3-lgpio")
    print()

if not is_ubuntu:
    print("• If lgpio continues to fail, compile pigpio from source:")
    print("  cd ~")
    print("  wget https://github.com/joan2937/pigpio/archive/master.zip")
    print("  unzip master.zip && cd pigpio-master")
    print("  make && sudo make install")
    print("  sudo pip3 install pigpio --break-system-packages")
    print("  sudo pigpiod")
    print("  sudo GPIOZERO_PIN_FACTORY=pigpio python3 demo.py")
    print()

    print("• Or try rpi-lgpio (recommended for Pi 5):")
    print("  sudo pip3 install rpi-lgpio --break-system-packages")
    print("  sudo python3 demo.py")
    print()

print("=" * 70)
