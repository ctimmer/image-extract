#
################################################################################
#
# MIT License
#
# Copyright (c) 2026 Curt Timmerman
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
#
################################################################################
#
# Cheap Yellow Display - ImageExtract demo
#

import os
from machine import SPI, Pin

import time
import random
import json

from modules.ili9341 import Display, color565
#from modules.xglcd_font import XglcdFont

from image_extract import ImageExtract

USE_SDCARD = True
PATH = ""

if USE_SDCARD :
    PATH = "/sd"

#-------------------------------------------------------------------------------
# DISPLAY initialize
#-------------------------------------------------------------------------------
DISPLAY_SPI_ID = 1
DISPLAY_BAUDRATE = 60_000_000
DISPLAY_SCK_PIN = 14
DISPLAY_MOSI_PIN = 13
DISPLAY_CS_PIN = 15
DISPLAY_DC_PIN = 2
DISPLAY_RST_PIN = 15
DISPLAY_BACKLIGHT_PIN = 21
#
DISPLAY_WIDTH = 320
DISPLAY_HEIGHT = 240
DISPLAY_ROTATION = 90
DISPLAY_WIDTH = 320
DISPLAY_HEIGHT = 240
#
WHITE = color565 (255,255,255)
BLACK = color565 (0,0,0)
RED = color565 (255,0,0)
GREEN = color565 (0,255,0)
BLUE = color565 (0,0,255)
BROWN = color565 (165,42,42)
YELLOW_ORANGE = color565 (255,179,67)

def initialize_display () :
    #print ("initialize_display")
    disp = None
    try :
        spi = SPI(DISPLAY_SPI_ID ,
                    baudrate = DISPLAY_BAUDRATE ,
                    sck = Pin (DISPLAY_SCK_PIN) ,
                    mosi = Pin (DISPLAY_MOSI_PIN))
        disp = Display (spi = spi ,
                        cs = Pin (DISPLAY_CS_PIN) ,
                        dc = Pin (DISPLAY_DC_PIN) ,
                        rst = Pin (DISPLAY_RST_PIN) ,
                        width = DISPLAY_WIDTH ,
                        height = DISPLAY_HEIGHT ,
                        rotation = DISPLAY_ROTATION)
        # Turn on display backlight
        backlight = Pin(DISPLAY_BACKLIGHT_PIN, Pin.OUT)
        backlight.on()
    except Exception as e :
        print ("init display:", e)
        pass
    gc.collect ()
    return disp

# end initialize_display #

#-------------------------------------------------------------------------------
## SD card initialize
#-------------------------------------------------------------------------------

SD_SPI_SLOT = 2
SD_MISO_PIN = 19
SD_MOSI_PIN = 23
SD_SCK_PIN = 18
SD_CS_PIN = 5

def initialize_sdcard (mount_dir = "/sd") :
    #print ("initialize_sdcard")
    if not USE_SDCARD :
        return
    from machine import SDCard
    try :
        sd = SDCard(slot = SD_SPI_SLOT ,
                    sck = Pin (SD_SCK_PIN) ,
                    miso = Pin (SD_MISO_PIN) ,
                    mosi = Pin (SD_MOSI_PIN) ,
                    cs = Pin (SD_CS_PIN))
        # Print SD card info (seems to be card size and sector size?)
        #print(sd.info())
        # Mount the SD card
        os.mount(sd, mount_dir)
    except Exception as e :
        print (e)
        return None
    gc.collect ()
    return mount_dir

# end initialize_sdcard

def display_text (text, image_ascii, x, y) :
    x_pos = x
    y_pos = y
    for char in text :
        img = image_ascii [char]  # (img, width, height)
        if img is not None :
            if x_pos + img [1] >= DISPLAY_WIDTH :
                x_pos = x
                y_pos += img [2]
                if (y_pos + img [2]) >= DISPLAY_HEIGHT :
                    break
            display.draw_sprite (img [0], x_pos, y_pos, img [1], img [2])
            x_pos += img [1]

def flip_image (img, width, height) :
    pixel_temp = bytearray (2)
    top_pixel_idx = 0              # first pixel
    bot_pixel_idx = len (img) - 2  # last pixel
    while bot_pixel_idx > top_pixel_idx :
        # save top pixel
        pixel_temp [0] = img [top_pixel_idx]
        pixel_temp [1] = img [top_pixel_idx + 1]
        # bottom pixel to top pixel
        img [top_pixel_idx] = img [bot_pixel_idx]
        img [top_pixel_idx + 1] = img [bot_pixel_idx + 1]
        # save pixel to bottom pixel
        img [bot_pixel_idx] = pixel_temp [0]
        img [bot_pixel_idx + 1] = pixel_temp [1]
        top_pixel_idx += 2
        bot_pixel_idx -= 2
    
def display_tarot (image_tarot,
                    x = 0,
                    y = 0) :
    cards_displayed = []
    x_pos = x
    y_pos = y
    for _ in range (3) :
        while True :
            card_idx = random.randint (0,21)
            if card_idx not in cards_displayed :
                break
        cards_displayed.append (card_idx)
        img, width, height = image_tarot [card_idx]  # (img, width, height)
        if img is not None :
            if True : # random.randint (0, 1) == 1 :
                flip_image (img, width, height)
            if x_pos + width >= DISPLAY_WIDTH :
                x_pos = x
                y_pos += height + 4
                if (y_pos + height) >= DISPLAY_HEIGHT :
                    return None
            display.draw_sprite (img, x_pos, y_pos, width, height)
            x_pos += width + 4
        else :
            return None

################################################################################
# MAIN
################################################################################

LONG_TEXT = "The quick brown fox jumps over the lazy dog"

display = initialize_display ()
initialize_sdcard ()

# Regular
tarot_150 = ImageExtract (f"{PATH}/tarot_150.bin")
image_ascii_20 = ImageExtract (f"{PATH}/ascii_20.bin")
image_ascii_30 = ImageExtract (f"{PATH}/ascii_30.bin")
tarot_50 = ImageExtract (f"{PATH}/tarot_50.bin")
tarot_100 = ImageExtract (f"{PATH}/tarot_100.bin")
#for start_idx in range (0, 100, 3) :
display.clear (BLACK)
display_tarot (tarot_150)

sys.exit ()
#image_ascii_30 = ImageExtract (f"{PATH}/pacifico_30.bin")
#image_ascii_30 = ImageExtract (f"{PATH}/websymbols_20.bin")
#image_ascii_30 = ImageExtract (f"{PATH}/armio_20.bin")
#image_ascii_30 = ImageExtract (f"{PATH}/inter_30.bin")

#image_extract_150.show ()
for font in [image_ascii_20, image_ascii_30] :
    for code in range(32, 127):
        char = chr(code)
        image_id = f"{code:03d}"
        font.rename_id (image_id, char)
    font.set_default_image_id ("invalid")

font = image_ascii_30
#image_extract_150.show ()
display.clear (BLACK)

display_text ("0123456789.+-", font, 10, 10)

display_text ("Curt Timmerman", font, 0, 50)
#img, width, height = font ["ab"]
#if img is not None :
#    display.draw_sprite (img, 240, 50, width, height)
display_text (LONG_TEXT, font, 0, 100)

#display.clear (WHITE)

image_ascii_20.shut_down ()
image_ascii_30.shut_down ()
