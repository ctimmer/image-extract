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
from machine import Pin, SPI, SoftSPI

import time
import random
import json

from modules.ili9341 import Display, color565
#from modules.xglcd_font import XglcdFont
from modules.xpt2046 import Touch

from image_extract import ImageExtract

USE_SDCARD = True

PATH = ""          # Changed by initialize_sdcard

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
#TOUCH_SoftSPI
TOUCH_BAUDRATE = 1_000_000
TOUCH_SCK_PIN = 25
TOUCH_MOSI_PIN = 32
TOUCH_MISO_PIN = 39
TOUCH_CS_PIN = 33
TOUCH_INT_PIN = 36
#
WHITE = color565 (255,255,255)
BLACK = color565 (0,0,0)
RED = color565 (255,0,0)
GREEN = color565 (0,255,0)
BLUE = color565 (0,0,255)
BROWN = color565 (165,42,42)
YELLOW = color565 (255, 255, 0)
YELLOW_ORANGE = color565 (255,179,67)
#
touch_x = None
touch_y = None
# 3. Callback function triggered on touch interrupt
def handle_touch (x, y):
    global touch_x
    global touch_y
    if touch_x is None :
        touch_x = DISPLAY_WIDTH - y
        touch_y = DISPLAY_HEIGHT - x
        #print(f"Touch detected at X: {touch_x}, Y: {touch_y}")
def reset_touch () :
    global touch_x
    global touch_y
    touch_y = None
    touch_x = None

def initialize_display () :
    #print ("initialize_display")
    disp = None
    try :
        spi_display = SPI(DISPLAY_SPI_ID ,
                            baudrate = DISPLAY_BAUDRATE ,
                            sck = Pin (DISPLAY_SCK_PIN) ,
                            mosi = Pin (DISPLAY_MOSI_PIN))
        disp = Display (spi = spi_display ,
                        cs = Pin (DISPLAY_CS_PIN) ,
                        dc = Pin (DISPLAY_DC_PIN) ,
                        rst = Pin (DISPLAY_RST_PIN) ,
                        width = DISPLAY_WIDTH ,
                        height = DISPLAY_HEIGHT ,
                        rotation = DISPLAY_ROTATION)
        # Turn on display backlight
        backlight = Pin(DISPLAY_BACKLIGHT_PIN, Pin.OUT)
        backlight.on()
        # 
        spi_touch = SoftSPI (baudrate = TOUCH_BAUDRATE,
                            sck = Pin (TOUCH_SCK_PIN),
                            mosi = Pin (TOUCH_MOSI_PIN),
                            miso = Pin (TOUCH_MISO_PIN))
        touch = Touch(spi_touch,
                      cs = Pin (TOUCH_CS_PIN),
                      int_pin = Pin (TOUCH_INT_PIN),
                      int_handler = handle_touch)
    except Exception as e :
        print ("init display:", e)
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
    PATH = "/sd"
    gc.collect ()
    return mount_dir

# end initialize_sdcard

def display_text (image_ascii, text, x, y, color_change = None) :
    x_pos = x
    y_pos = y
    for char in text :
        img, width, height = image_ascii [char]
        if img is not None :
            if x_pos + width >= DISPLAY_WIDTH :
                x_pos = x
                y_pos += height
                if (y_pos + height) >= DISPLAY_HEIGHT :
                    break
            if color_change is not None :
                image_ascii.change_image_colors (color_change)
            display.draw_sprite (img, x_pos, y_pos, width, height)
            x_pos += width
    
def display_tarot (image_tarot ,
                    card_index_list = None ,
                    x = 0 ,
                    y = 0 ,
                    spacing = 4) :
    flip_ret = []
    img_list = card_index_list
    if img_list is None :
        img_list = []
        while len (img_list) < 3 :
            card_idx = random.randint (0,21)
            if card_idx not in img_list :
                img_list.append (card_idx)
    #
    x_pos = x
    y_pos = y
    for card_idx in range (len (img_list)) :
        img, width, height = image_tarot [img_list [card_idx]]  # (img, width, height)
        if img is not None :
            if random.randint (0, 99) <= 50 :
                #flip_image (img, width, height)
                image_tarot.rotate_image_180 ()
                flip_ret.append (True)
            else :
                flip_ret.append (False)
            if x_pos + width >= DISPLAY_WIDTH :
                x_pos = x
                y_pos += height + spacing
                if (y_pos + height) >= DISPLAY_HEIGHT :
                    return flip_ret
            display.draw_sprite (img, x_pos, y_pos, width, height)
            x_pos += (width + spacing)
    return flip_ret

#-------------------------------------------------------------------------------
change_default = {          # White text, black backgroud
    BLACK : WHITE ,         # from color : to color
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

TAROT_IDS = [
    "fool" ,
    "magician" ,
    "high priestess" ,
    "empress" ,
    "emperor" ,
    "pope" ,
    "lovers" ,
    "chariot" ,
    "justice" ,
    "hermit" ,
    "whl of for" ,
    "strength" ,
    "hanged man" ,
    "death"  ,
    "temperance" ,
    "devil" ,
    "tower" ,
    "star" ,
    "moon" ,
    "sun" ,
    "judgment" ,
    "world"
    ]

################################################################################
# MAIN
################################################################################

display = initialize_display ()
initialize_sdcard ()

# Regular
tarot_150 = ImageExtract (f"{PATH}/tarot_150.bin")
#tarot_100 = ImageExtract (f"{PATH}/tarot_100.bin")
#tarot_50 = ImageExtract (f"{PATH}/tarot_50.bin")
image_ascii_20 = ImageExtract (f"{PATH}/ascii_20.bin")
image_ascii_30 = ImageExtract (f"{PATH}/ascii_30.bin")


for font_obj in [image_ascii_20, image_ascii_30] :
    for code in range (32, 127):
        char = chr(code)
        image_id = f"{code:03d}"
        font_obj.rename_id (image_id, char)
        if char == "?" :
            font_obj.set_default_image_id (char)

font = image_ascii_20
tarot = tarot_150

def display_setup () :
    display.clear (WHITE)
    display_text (font, "  Touch screen", 20, 10)
    display_text (font, "for tarot reading", 20, 30)
    
def display_reading () :
    card_list = []
    while len (card_list) < 3 :
        card_idx = random.randint (0,21)
        if card_idx not in card_list :
            card_list.append (card_idx)

    display.clear (WHITE)
    display_text (font, "Your daily tarot reading", 30, 10)
    cards_flipped = display_tarot (tarot,
                                    card_list ,
                                    16 ,
                                    40 ,
                                    spacing = 26)

    x_pos = 6
    y_pos = 200
    for list_idx, card_idx in enumerate (card_list) :
        text = TAROT_IDS [card_idx]
        text_len = len (text)
        # Adjust text length
        if text_len > 9 :
            text = text [:9]
        elif text_len < 9 :
            text = text + " " * (9 - text_len)
        color_change = None                    # card is right side up
        if cards_flipped [list_idx] :
            color_change = {WHITE : YELLOW}    # card is upside down
        # display card name
        display_text (font, text, x_pos, y_pos, color_change)
        x_pos += 106

################################################################################

display_setup ()

while True :
    if touch_x is not None :
        display_reading ()
        touch_y = None
        touch_x = None

image_ascii_20.shut_down ()
image_ascii_30.shut_down ()
tarot_150.shut_down ()

