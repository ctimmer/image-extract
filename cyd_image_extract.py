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
import json

from modules.ili9341 import Display, color565
#from modules.xglcd_font import XglcdFont

USE_SDCARD = True
PATH = ""

from image_extract import ImageExtract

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
    global PATH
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
    PATH = mount_dir
    return mount_dir

# end initialize_sdcard

################################################################################
# MAIN
################################################################################

display = initialize_display ()
initialize_sdcard ()

# Regular
ix_150 = ImageExtract (f"{PATH}/images_150.bin")
# Alternate
ix_100 = ImageExtract ()
ix_100.initialize_image_file (f"{PATH}/images_100.bin")

###
def display_image (ix ,
                   key : int|str ,
                    x : int = 0 ,
                    y : int = 0 ,
                    field_wh = None) :
    img, width, height = ix [key]
    #print (img, width, height)
    if img is not None :
        x_offset = 0
        y_offset = 0
        if field_wh is not None :
            x_offset, y_offset = ix.center_image (field_wh [0], field_wh [1])
            #print (x_offset, y_offset)
        display.draw_sprite (img, x + x_offset, y + y_offset, width, height)

#image_extract_150.show ()
for ids in [
    ["IMG_0209", "kennecott"] ,
    ["IMG_4851", "iditarod"] ,
    ["mccarthy_Slide242", "glacier"] ,
    ["mccarthy_Slide40", "cabin"] ,
    ["mccarthy_Slide68", "mountain"] ,
    ["mccarthy_Slide79", "bear"] ,
    ["mccarthy_Slide94", "river"]
    ] :
    ix_100.rename_id (ids [0], ids [1])
    ix_150.rename_id (ids [0], ids [1])
#image_extract_150.show ()

ix_100.set_default_image_id ("imagenotfound")
ix_150.set_default_image_id ("imagenotfound")

print ("Large images")
display.clear (WHITE)
#display_image_id_150 ("glacier", 5, 10) # only room for 2 images
#display_image_id_150 ("mountain", 160, 10)
display_window = (DISPLAY_WIDTH // 2, DISPLAY_HEIGHT)
display_image (ix_150, "bear", 0, 0, display_window)
display_image (ix_150, "river", 160, 0, display_window)
time.sleep (5)

print ("Small images")
display.clear (BLUE)
field_wh = (DISPLAY_WIDTH // 3, DISPLAY_HEIGHT // 2)
x_pos = 0
y_pos = 0
display_image (ix_100, 1, x_pos, y_pos, field_wh)
x_pos += field_wh [0]
display_image (ix_100, 2, x_pos, y_pos, field_wh)
x_pos += field_wh [0]
display_image (ix_100, 3, x_pos, y_pos, field_wh)

x_pos = 0
y_pos += field_wh [1]
display_image (ix_100, 4, x_pos, y_pos, field_wh)
x_pos += field_wh [0]
display_image (ix_100, 5, x_pos, y_pos, field_wh)
x_pos += field_wh [0]
display_image (ix_100, 6, x_pos, y_pos, field_wh)
time.sleep (5)

print ("Mixed images")
display.clear (BROWN)
large_wh = (DISPLAY_WIDTH // 2, DISPLAY_HEIGHT)
small_wh = (DISPLAY_WIDTH // 2, DISPLAY_HEIGHT // 2)
display_image (ix_150, "mountain", 0, 0, large_wh)
display_image (ix_100, "kennecott", 160, 0, small_wh)
display_image (ix_100, "iditarod", 160, 120, small_wh)
time.sleep (5)

print ("Error images")
display.clear (YELLOW_ORANGE)
display_image (ix_150, "bad", 20, 30)
display_image (ix_100, 999, 180, 30)

ix_100.shut_down ()
ix_150.shut_down ()
