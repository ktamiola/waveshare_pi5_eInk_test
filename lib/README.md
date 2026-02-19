# Waveshare e-Paper Library

This directory should contain the Waveshare e-Paper library from the official repository.

## Setup on Raspberry Pi

After cloning the official Waveshare repository on your Raspberry Pi:

```bash
cd ~
git clone https://github.com/waveshare/e-Paper.git
```

Then, in your project directory, create a symlink:

```bash
cd ~/waveshare_pi5_eInk_test/lib
ln -s ~/e-Paper/RaspberryPi_JetsonNano/python/lib/waveshare_epd ./waveshare_epd
```

**Or** copy the library directly:

```bash
cd ~/waveshare_pi5_eInk_test/lib
cp -r ~/e-Paper/RaspberryPi_JetsonNano/python/lib/waveshare_epd ./
```

## Required Files

The `waveshare_epd` directory should contain:
- `__init__.py`
- `epd7in5_V2.py` ← The V2 driver for 800×480 B/W display
- `epdconfig.py` ← Low-level SPI/GPIO configuration
- Other driver files (for different display models)

## Verify Installation

Test that the library is properly installed:

```bash
python3 -c "from waveshare_epd import epd7in5_V2; print('Library loaded successfully!')"
```

## For Windows Development

When developing on Windows (like this project), you don't need the actual library files here. The code will run on the Raspberry Pi where the library will be installed. This directory structure is just for reference and will be populated on the target device.
