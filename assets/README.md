# Assets Directory

This directory is for optional test images and resources.

## Supported Image Format

For the 7.5-inch B/W e-Paper display (800×480):
- Format: BMP, PNG, or JPEG
- Resolution: 800 × 480 pixels
- Color: 1-bit (black & white) or grayscale (will be converted)

## Loading Custom Images

You can load and display custom images in your Python code:

```python
from PIL import Image
from waveshare_epd import epd7in5_V2 as epd_driver

# Load image
image = Image.open('assets/sample.bmp')

# Convert to 1-bit if necessary
image = image.convert('1')

# Resize if necessary
if image.size != (800, 480):
    image = image.resize((800, 480))

# Display
epd = epd_driver.EPD()
epd.init()
epd.display(epd.getbuffer(image))
epd.sleep()
```

## Example Images

You can add test images here for testing the display. Recommended:
- `sample.bmp` - A 800×480 1-bit bitmap
- `logo.png` - Company/project logo
- `test_pattern.png` - Custom test patterns

## Creating Test Images

Use any image editor (GIMP, Photoshop, etc.) to create 800×480 images, then save as:
- BMP (1-bit or 8-bit grayscale)
- PNG (any format, will be converted)
- JPEG (any format, will be converted)

The demo.py script generates images programmatically, so this directory is optional.
