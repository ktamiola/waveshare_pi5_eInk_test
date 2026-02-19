#!/bin/bash
# Setup script for Waveshare e-Paper on Ubuntu (Raspberry Pi 5)

set -e

echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║  Waveshare e-Paper Setup for Ubuntu on Raspberry Pi 5             ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

# Check if running on Ubuntu
if ! grep -qi ubuntu /etc/os-release; then
    echo "⚠️  Warning: This script is designed for Ubuntu on Raspberry Pi 5"
    echo "   You appear to be running a different OS."
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "1. Checking if running with sudo..."
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Please run with sudo: sudo bash setup_ubuntu.sh"
    exit 1
fi
echo "✓ Running with sudo"
echo ""

echo "2. Installing system packages..."
apt-get update
apt-get install -y python3-pip python3-pil python3-numpy python3-gpiozero python3-dev
echo "✓ System packages installed"
echo ""

echo "3. Installing rpi-lgpio (RPi.GPIO compatible with Pi 5 support)..."
pip3 install rpi-lgpio --break-system-packages
echo "✓ rpi-lgpio installed"
echo ""

echo "4. Installing spidev..."
pip3 install spidev --break-system-packages
echo "✓ spidev installed"
echo ""

echo "5. Setting up user permissions..."
ACTUAL_USER=${SUDO_USER:-$USER}
echo "   Adding user '$ACTUAL_USER' to gpio and dialout groups..."
usermod -a -G dialout,gpio $ACTUAL_USER

# Create gpio group if it doesn't exist
getent group gpio || groupadd -f --system gpio
echo "✓ User groups configured"
echo ""

echo "6. Setting up GPIO device permissions..."
if [ -e /dev/gpiochip0 ]; then
    chown root:gpio /dev/gpiochip*
    chmod g+rw /dev/gpiochip*
    echo "✓ GPIO chip permissions set"
else
    echo "⚠️  /dev/gpiochip0 not found - will be set by udev rules after reboot"
fi
echo ""

echo "7. Setting up SPI device permissions..."
if [ -e /dev/spidev0.0 ]; then
    chown root:dialout /dev/spidev*
    chmod g+rw /dev/spidev*
    echo "✓ SPI device permissions set"
else
    echo "⚠️  /dev/spidev0.0 not found - enable SPI in /boot/firmware/config.txt"
fi
echo ""

echo "8. Creating udev rules for persistent permissions..."
cat > /etc/udev/rules.d/90-gpio.rules << 'EOF'
SUBSYSTEM=="gpio", KERNEL=="gpiochip*", GROUP="gpio", MODE="0660"
SUBSYSTEM=="spidev", GROUP="dialout", MODE="0660"
EOF
echo "✓ udev rules created"
echo ""

echo "9. Reloading udev rules..."
udevadm control --reload-rules
udevadm trigger
echo "✓ udev rules reloaded"
echo ""

echo "10. Checking SPI configuration..."
if ! grep -q "^dtparam=spi=on" /boot/firmware/config.txt 2>/dev/null && \
   ! grep -q "^dtparam=spi=on" /boot/config.txt 2>/dev/null; then
    echo "⚠️  SPI may not be enabled."
    echo "   To enable SPI, add this line to /boot/firmware/config.txt:"
    echo "   dtparam=spi=on"
    echo "   Then reboot."
else
    echo "✓ SPI appears to be enabled in config.txt"
fi
echo ""

echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║  Setup complete!                                                   ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""
echo "Next steps:"
echo ""
echo "1. Verify installation:"
echo "   python3 -c 'import RPi.GPIO; print(\"rpi-lgpio OK\")''"
echo ""
echo "2. Run diagnostics:"
echo "   sudo python3 diagnose_gpio.py"
echo ""
echo "3. Test the display:"
echo "   sudo python3 demo.py"
echo ""
echo "⚠️  IMPORTANT: You may need to log out and back in, or reboot,"
echo "   for group membership changes to take effect."
echo ""
read -p "Would you like to reboot now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Rebooting..."
    reboot
fi
