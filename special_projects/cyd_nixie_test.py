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
import micropython

import time
import json
import struct

decimal = None
try :
    import decimal
    from decimal import *
except :
    print ("decimal module missing")

from modules.ili9341 import Display, color565
from image_extract import ImageExtract

USE_SDCARD = True
PATH = ""       # changed by initialize_sdcard

# Regular
image_ascii_20 = None
image_ascii_30 = None
#image_ascii_20.show ()

image_nixie_30 = None
image_nixie_50 = None

WHITE = color565 (255,255,255)
BLACK = color565 (0,0,0)
RED = color565 (255,0,0)
GREEN = color565 (0,255,0)
BLUE = color565 (0,0,255)
BROWN = color565 (165,42,42)
YELLOW_ORANGE = color565 (255,179,67)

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
#DISPLAY_WIDTH = 240
#DISPLAY_HEIGHT = 320
#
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
    global PATH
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
    #gc.collect ()
    PATH = "/sd"
    return mount_dir

# end initialize_sdcard

TEXT_BG = WHITE
TEXT_COLOR = BLACK
def display_text (image_ascii, text, x, y, colors = None) :
    x_pos = x
    y_pos = y
    height_max = 0
    #colors = {   # override for testing
    #    TEXT_BG : BLUE ,
    #    TEXT_COLOR : GREEN
    #    }
    for char in text :
        img, width, height = image_ascii [char]  # (img, width, height)
        if img is not None :
            if colors is not None :
                image_ascii.change_image_colors (colors)
            if x_pos + width >= DISPLAY_WIDTH :
                x_pos = x
                y_pos += height
                if (y_pos + height) >= DISPLAY_HEIGHT :
                    break
            display.draw_sprite (img, x_pos, y_pos, width, height)
            x_pos += width
            if height > height_max :
                height_max = height
    return height_max

nixie_specials = {
    "+" : "nixie_plus" ,
    "-" : "nixie_minus" ,
    " " : "nixie_off"
    }
nixie_digits = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]
def display_nixie_char (image_nixie, digit, decimal_point, x, y) :
    nixie_key = None
    if digit in nixie_specials :
        nixie_key = nixie_specials [digit]
    elif digit in nixie_digits :
        nixie_key = f'nixie_{digit}'
        if decimal_point :
            nixie_key += "_dp"
    else :
        nixie_key = nixie_specials [" "]
    #
    img, width, height = image_nixie [nixie_key]
    if img is not None :
        if x + width >= DISPLAY_WIDTH :
            return None
        if (y + height) >= DISPLAY_HEIGHT :
            return None
        display.draw_sprite (img, x, y, width, height)
        return width, height
    #
    return None

def display_nixie_text (image_nixie,
                        text,
                        x,
                        y,
                        spacing = 0) :
    x_pos = x
    y_pos = y
    h_max = 0
    text_len = len (text)
    for idx, char in enumerate (text) :
        #print (idx, char)
        if char == "." :
            continue
        decimal_point = False
        if idx + 1 < text_len :
            if text [idx + 1] == "." :
                decimal_point = True
        width_height = display_nixie_char (image_nixie,
                                            char,
                                            decimal_point,
                                            x_pos,
                                            y_pos)
        #print (width_height)
        if width_height is not None :
            x_pos += (width_height [0] + spacing)
            if width_height [1] > h_max :
                h_max = width_height [1]
    return h_max

def align_decimals (decimal_number,
                      decimal_suffix = ".00") :
    decimal_str = str (decimal_number)
    if len (decimal_str) <= 0 :
        return "0" + decimal_suffix
    decimal_suffix_len = len (decimal_suffix)
    decimal_scale = decimal_suffix_len - 1
    #decimal_point = decimal_suffix [0:1]
    #
    decimal_point_idx = decimal_str.find (decimal_suffix [0:1])
    if decimal_point_idx == -1 :
        # No decimal point
        decimal_str += decimal_suffix 
    else :
        # Add/remove zeros if needed
        decimal_len = (len (decimal_str) - decimal_point_idx) - 1
        if decimal_len < decimal_scale :
            # Add zeros
            decimal_str += decimal_suffix [1:(decimal_suffix_len - decimal_len)]
        elif decimal_len > decimal_scale :
            # Truncate zeros
            decimal_str = decimal_str [0:-((decimal_len - decimal_scale) + 0)]
    return decimal_str

def test_decimal (suffix = ".00") :
    if decimal is None :
        return                   # module missing, skip test
    font = image_ascii_30
    nixie = image_nixie_30
    decimal_suffix = suffix
    decimal_suffix_len = len (decimal_suffix)
    decimal_scale = decimal_suffix_len - 1
    decimal_point = decimal_suffix [0:1]
    stock_prices = [
        ["APPL", DecimalNumber ("346.21239876")] ,
        ["GOOG", DecimalNumber ("271.70")] ,
        ["GOLD", DecimalNumber ("3539.98")] ,
        ["SILVER", DecimalNumber ("41.73")] ,
        ["CURT", DecimalNumber ("1950.11")] ,
        ["BITCUR", DecimalNumber ("200101.67")]
        ]
    display.clear (BROWN)
    ticker_x = 5
    ticker_y = 5
    price_x = 150
    price_y = 5
    height = display_text (font, "Ticker", ticker_x, ticker_y)
    display_text (font, " Price ", price_x, price_y)
    ticker_y += height + 4
    price_y += height + 4
    for idx, tick in enumerate (stock_prices) :
        ticker = f"{tick [0]:<6}"
        price = align_decimals (tick[1], suffix)
        price = f"{price:>10}"   # set to lenght with leading spaces
        # display ticker symbol and price
        display_text (font, ticker, ticker_x, ticker_y)
        height_max = display_nixie_text (nixie,
                                         price ,
                                         price_x,
                                         price_y,
                                         spacing=2)
        if height_max is not None :
            ticker_y += height_max + 2
            price_y += height_max + 2

#-------------------------------------------------------------------------------
change_default = {          # White text, black backgroud
    BLACK : WHITE ,
    WHITE : BLACK
    }
def image_change_colors_16 (mv_img,
                            width,
                            height,
                            color_dict = change_default) :
    length = (width * height) * 2  # 16 bit
    idx = 0
    for idx in range (0, length, 2) :
        buffer_color = (mv_img [idx] << 8) | mv_img [idx+1]
        if buffer_color in color_dict :
            new_color = color_dict [buffer_color]
            mv_img [idx] = (new_color & 0xff00) >> 8
            mv_img [idx + 1] = new_color & 0xff

################################################################################
# MAIN
################################################################################

LONG_TEXT = "The quick brown fox jumps over the lazy dog"

display = initialize_display ()
initialize_sdcard ()

# Nixie images
image_nixie_50 = ImageExtract (f"{PATH}/nixie_50.bin")
image_nixie_30 = ImageExtract (f"{PATH}/nixie_30.bin")
#image_nixie_30.show ()

# Ascii images
image_ascii_30 = ImageExtract (f"{PATH}/ascii_30.bin")
#image_ascii_30 = ImageExtract (f"{PATH}/inter_30.bin")
image_ascii_20 = ImageExtract (f"{PATH}/ascii_20.bin")

# Assign character id to image
for ascii_obj in [image_ascii_20, image_ascii_30] :
    for code in range (32, 127):
        char = chr (code)
        image_id = f"{code:03d}"
        ascii_obj.rename_id (image_id, char)
    ascii_obj.set_default_image_id ("invalid")

for nixie_obj in [image_nixie_30, image_nixie_50] :
    nixie_obj.set_default_image_id ("nixie_off")

font_sm = image_ascii_20
font_lg = image_ascii_30
nixie_sm = image_nixie_30
nixie_lg = image_nixie_50
font = font_sm      # default
nixie = nixie_sm    # default
#
display.clear (BLACK)
#display.clear (WHITE)

x_pos = 10
y_pos = 5
for val, format_str in [
        [123.456, "{:+11.2f}"] ,
        [123.456, "{: 11.3f}"] ,
        [-123.456, "{:+011.2f}"] ,
        [-12, "{:10d}"] ,
        [12345.678, "{:+11.3f}"] ,
        [-0.456, "{:+011.2f}"] ,
        [0.456, "{:+11.2f}"]
        ] :
    formatted = format_str.format (val)
    #print (formatted)
    height_max = display_nixie_text (nixie,
                                     formatted,
                                     x_pos,
                                     y_pos,
                                     spacing=2)
    #print ("height_max:", height_max)
    y_pos += (height_max + 2)
time.sleep (5)

test_decimal ()
       
image_ascii_20.shut_down ()
image_ascii_30.shut_down ()

image_nixie_30.shut_down ()
image_nixie_50.shut_down ()
