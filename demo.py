#!/usr/bin/env python3
"""
Waveshare 7.5" e-Paper V2 Demo
===============================
Demonstrates the Waveshare 7.5-inch B/W e-Paper display (V2, 800×480)
connected via e-Paper Driver HAT to Raspberry Pi 5.

Panel: 075BN-T7-D2
Resolution: 800 × 480 pixels, 1-bit (black & white)
Driver IC: UC8179 / GD7965

IMPORTANT PRECAUTIONS:
- Always call epd.sleep() when done to avoid damaging the display
- After several partial refreshes, perform a full refresh to clear ghosting
- Minimum recommended refresh interval: 180 seconds for production use
- Refresh at least once every 24 hours if in continuous use
- Operating temperature: 0–50 °C
"""

import sys
import time
from datetime import datetime
from typing import Tuple

# Add lib directory to path to import waveshare_epd
sys.path.insert(0, './lib')

try:
    from waveshare_epd import epd7in5_V2 as epd_driver
except Exception as e:
    error_msg = str(e)
    if "BadPinFactory" in type(e).__name__ or "BadPinFactory" in error_msg or "gpiochip" in error_msg or "gpiomem" in error_msg:
        print("\n" + "=" * 60)
        print("ERROR: GPIO Access Denied")
        print("=" * 60)
        print("\nThis script requires root privileges to access GPIO pins.")
        print("Please run the script with sudo:\n")
        print("    sudo python3 demo.py\n")
        print("=" * 60 + "\n")
        sys.exit(1)
    else:
        raise

from PIL import Image, ImageDraw, ImageFont

# Display constants
EPD_WIDTH = 800
EPD_HEIGHT = 480


def load_fonts() -> Tuple[ImageFont.FreeTypeFont, ImageFont.FreeTypeFont, ImageFont.FreeTypeFont]:
    """
    Load fonts for rendering text on the display.
    Tries to load system fonts, falls back to default if unavailable.
    
    Returns:
        Tuple of (large_font, medium_font, small_font)
    """
    try:
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    except (IOError, OSError):
        print("Warning: Could not load DejaVuSans-Bold, using default font")
        font_large = ImageFont.load_default()
    
    try:
        font_medium = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
    except (IOError, OSError):
        print("Warning: Could not load DejaVuSans medium, using default font")
        font_medium = ImageFont.load_default()
    
    try:
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    except (IOError, OSError):
        print("Warning: Could not load DejaVuSans small, using default font")
        font_small = ImageFont.load_default()
    
    return font_large, font_medium, font_small


def draw_checkerboard(draw: ImageDraw.ImageDraw, square_size: int = 40) -> None:
    """
    Draw a checkerboard pattern on the image.
    
    Args:
        draw: PIL ImageDraw object
        square_size: Size of each checkerboard square in pixels
    """
    print("  Drawing checkerboard pattern...")
    for y in range(0, EPD_HEIGHT, square_size):
        for x in range(0, EPD_WIDTH, square_size):
            # Calculate checkerboard pattern (alternate black/white)
            is_black = ((x // square_size) + (y // square_size)) % 2 == 0
            color = 0 if is_black else 255
            draw.rectangle([x, y, x + square_size, y + square_size], fill=color)


def draw_text_card(draw: ImageDraw.ImageDraw, 
                   font_large: ImageFont.FreeTypeFont,
                   font_medium: ImageFont.FreeTypeFont,
                   font_small: ImageFont.FreeTypeFont) -> None:
    """
    Draw a text card with device information and current date/time.
    
    Args:
        draw: PIL ImageDraw object
        font_large: Large font for title
        font_medium: Medium font for specs
        font_small: Small font for details
    """
    print("  Drawing text card...")
    
    # Title
    title = "Waveshare 7.5\" e-Paper V2"
    # Use textbbox to get text size
    bbox = draw.textbbox((0, 0), title, font=font_large)
    title_width = bbox[2] - bbox[0]
    draw.text(((EPD_WIDTH - title_width) // 2, 50), title, font=font_large, fill=0)
    
    # Specifications
    specs = [
        "800 × 480 px   B/W",
        "Panel: 075BN-T7-D2",
        "Host: Raspberry Pi 5",
        "Driver IC: UC8179 / GD7965"
    ]
    
    y_offset = 150
    for spec in specs:
        bbox = draw.textbbox((0, 0), spec, font=font_medium)
        spec_width = bbox[2] - bbox[0]
        draw.text(((EPD_WIDTH - spec_width) // 2, y_offset), spec, font=font_medium, fill=0)
        y_offset += 50
    
    # Current date and time
    now = datetime.now()
    datetime_str = now.strftime("%Y-%m-%d %H:%M:%S")
    bbox = draw.textbbox((0, 0), datetime_str, font=font_small)
    dt_width = bbox[2] - bbox[0]
    draw.text(((EPD_WIDTH - dt_width) // 2, 400), datetime_str, font=font_small, fill=0)
    
    # Border
    draw.rectangle([10, 10, EPD_WIDTH - 10, EPD_HEIGHT - 10], outline=0, width=3)


def draw_geometric_shapes(draw: ImageDraw.ImageDraw) -> None:
    """
    Draw various geometric shapes to test rendering capabilities.
    
    Args:
        draw: PIL ImageDraw object
    """
    print("  Drawing geometric shapes...")
    
    # Filled rectangle
    draw.rectangle([50, 50, 200, 150], fill=0, outline=0)
    
    # Outlined rectangle
    draw.rectangle([50, 200, 200, 300], outline=0, width=5)
    
    # Filled circle
    draw.ellipse([250, 50, 400, 200], fill=0, outline=0)
    
    # Outlined circle
    draw.ellipse([250, 250, 400, 400], outline=0, width=5)
    
    # Filled polygon (triangle)
    draw.polygon([(450, 150), (550, 50), (650, 150)], fill=0, outline=0)
    
    # Outlined polygon (triangle)
    draw.polygon([(450, 400), (550, 300), (650, 400)], outline=0, width=5)
    
    # Various lines
    draw.line([(50, 350), (750, 350)], fill=0, width=3)
    draw.line([(400, 50), (400, 430)], fill=0, width=3)
    
    # Diagonal lines
    draw.line([(450, 50), (750, 250)], fill=0, width=2)
    draw.line([(450, 250), (750, 50)], fill=0, width=2)


def draw_gradient(draw: ImageDraw.ImageDraw) -> None:
    """
    Draw a horizontal dithered gradient from black to white.
    Uses simple threshold dithering for 1-bit display.
    
    Args:
        draw: PIL ImageDraw object
    """
    print("  Drawing dithered gradient...")
    
    for x in range(EPD_WIDTH):
        # Calculate gradient value (0 = black, 1 = white)
        gradient_value = x / EPD_WIDTH
        
        for y in range(EPD_HEIGHT):
            # Simple threshold dithering
            threshold = ((x % 8) + (y % 8) * 8) / 64.0
            color = 255 if gradient_value > threshold else 0
            draw.point((x, y), fill=color)


def demo_partial_refresh(epd: epd_driver.EPD,
                         image: Image.Image,
                         draw: ImageDraw.ImageDraw,
                         font_medium: ImageFont.FreeTypeFont) -> None:
    """
    Demonstrate partial refresh by updating a clock display.
    
    Args:
        epd: EPD driver instance
        image: PIL Image object
        draw: PIL ImageDraw object
        font_medium: Font for clock display
    """
    print("  Demonstrating partial refresh (updating clock)...")
    
    # Switch to partial refresh mode
    epd.init_Part()
    
    # Display clock for 5 updates
    for i in range(5):
        # Clear clock area
        draw.rectangle([200, 200, 600, 280], fill=255)
        
        # Draw current time
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        bbox = draw.textbbox((0, 0), time_str, font=font_medium)
        time_width = bbox[2] - bbox[0]
        draw.text(((EPD_WIDTH - time_width) // 2, 220), time_str, font=font_medium, fill=0)
        
        # Partial display update (much faster than full refresh)
        epd.displayPart(epd.getbuffer(image))
        time.sleep(1)


def demo_fast_refresh(epd: epd_driver.EPD,
                     image: Image.Image,
                     draw: ImageDraw.ImageDraw,
                     font_medium: ImageFont.FreeTypeFont) -> None:
    """
    Demonstrate fast refresh mode with a simple animation.
    
    Args:
        epd: EPD driver instance
        image: PIL Image object
        draw: PIL ImageDraw object
        font_medium: Font for text display
    """
    print("  Demonstrating fast refresh mode...")
    
    # Switch to fast refresh mode
    epd.init_Fast()
    
    # Animate a moving box
    for x in range(0, EPD_WIDTH - 100, 50):
        # Clear image
        draw.rectangle([0, 0, EPD_WIDTH, EPD_HEIGHT], fill=255)
        
        # Draw moving box
        draw.rectangle([x, 190, x + 100, 290], fill=0, outline=0)
        draw.text(((EPD_WIDTH - 200) // 2, 220), "Fast Refresh", font=font_medium, fill=0)
        
        # Fast display update (~1.2 seconds)
        epd.display_Fast(epd.getbuffer(image))


def main() -> None:
    """
    Main demo function that executes all test patterns.
    """
    print("\n" + "=" * 60)
    print("Waveshare 7.5\" e-Paper V2 Demo")
    print("Panel: 075BN-T7-D2 (800×480, B/W)")
    print("=" * 60 + "\n")
    
    epd = None
    
    try:
        # Initialize display
        print("1. Initializing display...")
        epd = epd_driver.EPD()
        epd.init()
        print("   Display initialized successfully\n")
        
        # Load fonts
        font_large, font_medium, font_small = load_fonts()
        
        # Test 1: Full clear to white
        print("2. Clearing display to white...")
        epd.Clear()
        time.sleep(2)
        print("   Display cleared\n")
        
        # Test 2: Checkerboard pattern
        print("3. Test Pattern: Checkerboard")
        image = Image.new('1', (EPD_WIDTH, EPD_HEIGHT), 255)
        draw = ImageDraw.Draw(image)
        draw_checkerboard(draw, square_size=40)
        epd.display(epd.getbuffer(image))
        time.sleep(3)
        print("   Checkerboard displayed\n")
        
        # Test 3: Text card with device info
        print("4. Test Pattern: Text Card")
        image = Image.new('1', (EPD_WIDTH, EPD_HEIGHT), 255)
        draw = ImageDraw.Draw(image)
        draw_text_card(draw, font_large, font_medium, font_small)
        epd.display(epd.getbuffer(image))
        time.sleep(3)
        print("   Text card displayed\n")
        
        # Test 4: Geometric shapes
        print("5. Test Pattern: Geometric Shapes")
        image = Image.new('1', (EPD_WIDTH, EPD_HEIGHT), 255)
        draw = ImageDraw.Draw(image)
        draw_geometric_shapes(draw)
        epd.display(epd.getbuffer(image))
        time.sleep(3)
        print("   Geometric shapes displayed\n")
        
        # Test 5: Gradient (dithered)
        print("6. Test Pattern: Dithered Gradient")
        print("   (This may take a moment to render...)")
        image = Image.new('1', (EPD_WIDTH, EPD_HEIGHT), 255)
        draw = ImageDraw.Draw(image)
        draw_gradient(draw)
        epd.display(epd.getbuffer(image))
        time.sleep(3)
        print("   Gradient displayed\n")
        
        # Test 6: Partial refresh demo
        print("7. Test Pattern: Partial Refresh Demo")
        image = Image.new('1', (EPD_WIDTH, EPD_HEIGHT), 255)
        draw = ImageDraw.Draw(image)
        draw.text((250, 150), "Partial Refresh Demo", font=font_large, fill=0)
        draw.text((300, 350), "Watch the clock update", font=font_small, fill=0)
        epd.display(epd.getbuffer(image))
        time.sleep(2)
        demo_partial_refresh(epd, image, draw, font_medium)
        print("   Partial refresh demonstrated\n")
        
        # Test 7: Fast refresh demo
        print("8. Test Pattern: Fast Refresh Demo")
        image = Image.new('1', (EPD_WIDTH, EPD_HEIGHT), 255)
        draw = ImageDraw.Draw(image)
        demo_fast_refresh(epd, image, draw, font_medium)
        print("   Fast refresh demonstrated\n")
        
        # Final cleanup: Full refresh and clear
        print("9. Final cleanup...")
        epd.init()  # Back to full refresh mode
        epd.Clear()
        print("   Display cleared\n")
        
        # Put display to sleep (CRITICAL - prevents damage)
        print("10. Putting display to sleep...")
        epd.sleep()
        print("   Display is now in sleep mode\n")
        
        print("=" * 60)
        print("Demo completed successfully!")
        print("=" * 60 + "\n")
        
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user (Ctrl+C)")
        print("Cleaning up...")
        if epd is not None:
            epd.init()
            epd.Clear()
            epd.sleep()
        epd_driver.epdconfig.module_exit(cleanup=True)
        print("Cleanup complete.\n")
        
    except Exception as e:
        print(f"\n\nERROR: {type(e).__name__}: {e}")
        print("Cleaning up...")
        if epd is not None:
            try:
                epd.sleep()
            except:
                pass
        epd_driver.epdconfig.module_exit(cleanup=True)
        print("Cleanup complete.\n")
        sys.exit(1)
        
    finally:
        # Always release GPIO resources
        epd_driver.epdconfig.module_exit(cleanup=True)


if __name__ == "__main__":
    main()
