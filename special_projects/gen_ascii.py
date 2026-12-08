#
################################################################################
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
"""Builds image files for characters (32-126) from ttf/otf font in png format

Args:
    --fd: Font directory
    --fn: Font file name (ttf/otf)
    --bg r g b: Background color (default: white)
    --fg r g b: Foreground (text) color (default: black)
    -b.--borders w h: sets border width (pixels) for width and height
    -u,--undither: Turns off dithering (default: false)
    -f,--fixed: Processes fixed pitch fonts (default: proportional)
    --working_font_size: Internal font size use to generate font images

"""
import os
import argparse
from PIL import Image, ImageDraw, ImageFont

FONT_NAME_DEFAULT = "SpaceMono-Bold.ttf"

args = None
BG_COLOR = None              # background
FG_COLOR = None              # foreground (text)
FONT_DIR = None              # font directory
FONT_NAME = None             # ttf file name
FONT = None
FONT_SIZE = None
FIXED_PITCH = None           # bool default: False
CROP_WIDTH_BORDER = None     # pixeld default: 2
CROP_HEIGHT_BORDER = None    # pixels default: 2
UNDITHER = None              # bool default: False
IMAGE_DIR = None             # image file goes here

IMAGE_WIDTH = 800            # big enough to fit any font
IMAGE_HEIGHT = 600
TEXT_X = 30          # font image position to add borders around font image
TEXT_Y = 30

CODE_MIN = 32
CODE_MAX = 127
CODE_RANGE = None # [CODE_MIN, CODE_MAX]

def parse_arguments () :
    """parse command line arguments and set up image build parameters
    """
    # globals will be updated
    global args
    global BG_COLOR
    global FG_COLOR
    global FONT_DIR
    global FONT_NAME
    global CROP_WIDTH_BORDER
    global CROP_HEIGHT_BORDER
    global FIXED_PITCH
    global UNDITHER
    global CODE_RANGE
    global IMAGE_DIR
    global FONT_SIZE
    WHITE = (255,255,255)
    BLACK = (0,0,0)
    #
    parser = argparse.ArgumentParser(description="Build image files from font.")
    #
    parser.add_argument ("-b",
                        "--borders" ,
                        nargs=2 ,
                        default=(4,2) ,
                        type=int ,
                        help="borders w, h")
    parser.add_argument('-u', '--undither',
                        default=False ,
                        action='store_true' ,
                        help='Disable char dithering')
    parser.add_argument('-f', '--fixed',
                        default=False ,
                        action='store_true' ,
                        help='Fixed pitch font')
    parser.add_argument('--fd',
                        type=str ,
                        default="./fonts" ,
                        help='Font directory')
    parser.add_argument('--fn',
                        type=str ,
                        default=FONT_NAME_DEFAULT ,
                        help='Font file name')
    parser.add_argument ("--bg" ,
                        nargs=3 ,
                        default=(255, 255, 255) ,  # WHITE
                        type=int ,
                        help="Background color: r g b")
    parser.add_argument ("--fg" ,
                        nargs=3 ,
                        default=(0, 0, 0) ,        # BLACK
                        type=int ,
                        help="Foreground (text) color: r g b")
    parser.add_argument ("--working_font_size" ,
                        default=200 ,                   # font size
                        type=int ,
                        help="Internal working font size")
    parser.add_argument ("--code_range" ,
                        nargs=2 ,
                        default=(CODE_MIN, CODE_MAX) ,  # All printable
                        type=int ,
                        help="Foreground (text) color: r g b")
    parser.add_argument('-id', '--image_directory',        # output image dir
                        type=str ,
                        default="images/ascii" ,
                        help='Output image directory')

    # Set the parameter variables
    args = parser.parse_args()
    BG_COLOR = (args.bg [0], args.bg [1], args.bg [2])
    FG_COLOR = (args.fg [0], args.fg [1], args.fg [2])
    FONT_DIR = args.fd
    FONT_NAME = args.fn
    CROP_WIDTH_BORDER = args.borders [0]
    CROP_HEIGHT_BORDER = args.borders [1]
    FIXED_PITCH = args.fixed
    UNDITHER = args.undither
    CODE_RANGE = [args.code_range [0], args.code_range [1]]
    FONT_SIZE = args.working_font_size
    IMAGE_DIR = args.image_directory
    #
    print ("Background color......", BG_COLOR)
    print ("Foreground color......", FG_COLOR)
    print ("Font directory........", FONT_DIR)
    print ("Font file name........", FONT_NAME)
    print ("Fixed pitch...........", FIXED_PITCH)
    print ("Crop width border.....", CROP_WIDTH_BORDER)
    print ("Crop height border....", CROP_HEIGHT_BORDER)
    print ("Image directory.......", IMAGE_DIR)
    print ("Undither..............", UNDITHER)
    print ("Code range............", CODE_RANGE)
    # Sanity checks
    if BG_COLOR == FG_COLOR :
        raise ValueError("BG color can't be the same as FG color.")
    if UNDITHER :
        if FG_COLOR != BLACK :
            raise ValueError("Undither only works with FG=BLACK.")
    if CODE_RANGE [0] < CODE_MIN \
    or CODE_RANGE [1] > CODE_MAX \
    or CODE_RANGE [0] >= CODE_RANGE [1] :
        raise ValueError("Invalid code_range.")

def find_char_pos (img) :
    """returns upper left, lower right coordinates of font character

    Args:
        img: Image object containing single font character
        
    Returns:
        x_min: upper left x pixel
        y_min: upper left y pixel
        x_max: lower right x pixel
        y_max: lower right y pixel
    Note:
        x_min will be None for blank image
    """
    x_min = None
    y_min = None
    x_max = 0
    y_max = 0
    width = img.size [0]
    height = img.size [1]
    pixels = img.load() # create the pixel map
    for w_idx in range (width) : # for every pixel:
        for h_idx in range (height) :
            if pixels[w_idx, h_idx] != BG_COLOR :
                if x_min is None :    # First time
                    x_min = w_idx
                    y_min = h_idx
                    x_max = w_idx
                    y_max = h_idx
                else :
                    if w_idx < x_min :
                        x_min = w_idx
                    if h_idx < y_min :
                        y_min = h_idx
                    if w_idx > x_max :
                        x_max = w_idx
                    if h_idx > y_max :
                        y_max = h_idx
    return x_min, y_min, x_max, y_max

def undither (img) :
    width = img.size [0]
    height = img.size [1]
    pixels = img.load () # create the pixel map
    for w_idx in range (width) : # for every pixel:
        for h_idx in range (height) :
            if pixels [w_idx, h_idx] == FG_COLOR \
            or pixels [w_idx, h_idx] == BG_COLOR :
                continue    # skip solids
            # r == 1 very dark shade, r == 254 vary light shade
            if pixels [w_idx, h_idx][0] < 220 :       # Gray shade cutoff
                # change to black if not white
                pixels [w_idx, h_idx] = FG_COLOR
            else :
                pixels [w_idx, h_idx] = BG_COLOR

def get_char_image_range () :
    """returns minimum x,y and maximum x,y coordinates of all font characters
        
    Returns:
        x_min: minimum x pixel
        y_min: minimum y pixel
        x_max: maximum x pixel
        y_max: maximum y pixel
    Note:
        x_min will be None if all images are blank
    """
    char_x_min = None
    char_y_min = None
    char_x_max = 0
    char_y_max = 0
    for code in range (*CODE_RANGE):
        char = chr(code)
        img = Image.new("RGB", (IMAGE_WIDTH, IMAGE_HEIGHT), color = BG_COLOR) 
        draw = ImageDraw.Draw (img)
        draw.text((TEXT_X, TEXT_Y), char, font = FONT, fill = FG_COLOR)
        x_min, y_min, x_max, y_max = find_char_pos (img)
        #print ("get_range:",x_min, y_min, x_max, y_max)
        if x_min is None :
            continue         # space
        #print (x_min, y_min, x_max, y_max)
        if char_x_min is None :
            char_x_min = x_min
            char_y_min = y_min
            char_x_max = x_max
            char_y_max = y_max
        else :
            if x_min < char_x_min :
                char_x_min = x_min
            if y_min < char_y_min :
                char_y_min = y_min
            if x_max > char_x_max :
                char_x_max = x_max
            if y_max > char_y_max :
                char_y_max = y_max
    return char_x_min, char_y_min, char_x_max, char_y_max

def generate_fixed () :
    """Generate images that are all the same size
    Typically used with fixed pitch fonts
    """
    x_min, y_min, x_max, y_max = get_char_image_range ()
    crop = (x_min - CROP_WIDTH_BORDER ,
            y_min - CROP_HEIGHT_BORDER ,
            x_max + CROP_WIDTH_BORDER ,
            y_max + CROP_HEIGHT_BORDER)
    for code in range (*CODE_RANGE):
        char = chr (code)
        img = Image.new("RGB", (IMAGE_WIDTH, IMAGE_HEIGHT), color = BG_COLOR) 
        draw = ImageDraw.Draw (img)
        draw.text ((TEXT_X, TEXT_Y), char, font = FONT, fill = FG_COLOR)
        img = img.crop (crop)
        if UNDITHER :
            undither (img)
        file_stem = f"{code:03d}"
        img.save(f"images/ascii/{file_stem}.png")

def generate_variable () :
    """Generate images that are the same height with widths based on char width
    Typically used with proportional fonts
    """
    char_x_min, char_y_min, char_x_max, char_y_max = get_char_image_range ()
    space_width = (char_y_max - char_y_min) // 4
    for code in range (*CODE_RANGE):
        char = chr(code)
        img = Image.new("RGB", (IMAGE_WIDTH, IMAGE_HEIGHT), color = BG_COLOR) 
        draw = ImageDraw.Draw (img)
        draw.text((TEXT_X, TEXT_Y), char, font = FONT, fill = FG_COLOR)
        x_min, y_min, x_max, y_max = find_char_pos (img)
        if x_min == None :
            crop = (char_x_min - CROP_WIDTH_BORDER ,
                    char_y_min - CROP_HEIGHT_BORDER ,
                    char_x_min + space_width ,
                    char_y_max + CROP_HEIGHT_BORDER)
        else :
            crop = (x_min - CROP_WIDTH_BORDER ,
                    char_y_min - CROP_HEIGHT_BORDER ,
                    x_max + CROP_WIDTH_BORDER ,
                    char_y_max + CROP_HEIGHT_BORDER)
        img = img.crop (crop)
        if UNDITHER :
            undither (img)
        file_stem = f"{code:03d}"
        img.save(f"images/ascii/{file_stem}.png")

################################################################################
# MAIN
################################################################################

parse_arguments ()

os.makedirs (IMAGE_DIR, exist_ok=True)
font_path = f"{FONT_DIR}/{FONT_NAME}"
FONT = ImageFont.truetype(font_path, FONT_SIZE)

if FIXED_PITCH :
    generate_fixed ()
else :
    generate_variable ()
