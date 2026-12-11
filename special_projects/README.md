# Special Projects

Applications for testing image_extract.py

## Quick start

- If you have a CheapYellowDisplay (320x240, ili9341)
  - Flash CYD device with micropython
  - Clone this repository
  - cd image-extract/special_projects
 

## Applications

__cyd_ascii_test.py__ Creates 2 image_extract input files.

- Set up
  - run build_ascii.bsh
    - Runs: gen_ascii.py 
      - builds 95 character files in images/ascii
      - file names: 032.png, 033.png, 034.png ...
      - file name numbers are the decimal value of the character
      - input to build_image_file.py
    - Runs: build_image_file.py (twice)
      - Creates 2 files that are input to image_extract
        - extracts/ascii_20.bin image characters 20 pixels height
        - extracts/ascii_30.bin image characters 30 pixels height
        - Copy these 2 files to your micropython device

run "cyd_ascii_test.py" on device

Smaller font

![small font](./images/ascii_text_1.png)

Larger font

![large font](./images/ascii_text_2.png)

__gen_ascii.py__ Builds raw character images from ttf/otf truetype files.

- Parameters
  - --borders w h
    - pixels around font character
      - w for sides
      - h for top/bottom
      - default: 4 2
  - -u, --undither
    - prevents font dithering
    - Used rarely
    - default: False
  - -f, --fixed
    - set for fixed fonts
    - default: False
  - --fd
    - ttf font directory
    - default: "./fonts"
  - --fn
    - ttf font name
    - default: "SpaceMono-Bold.ttf"
  - --bg
    - background color
    - default: 255 255 255 (white)
  - --fg
    - foreground (text) color
    - default: 0 0 0 (black)
  - --working_font_size
    - internal font size
    - rarely changed
    - default: 200
  - --code_range start end
    - decimal range for generating character files
    - default: 32 127
  - -id --image_directory
    - output image file goes here
    - default: "images/ascii"


__cyd_nixie_test.py__ Simulated nixie tube display

- Setup
  - run build_nixie.bsh
  - Creates 2 image_extract files
    - extracts/nixie_30.bin
    - extracts/nixie_50.bin
    - Copy these files to the micropython device

- run "cyd_nixie_test.py" on CYD device
  - displays 2 screens with simulated nixie tubes.

__build_image_file.py__

- Parameters
  - --output filename
    - output file name (raw files)
    - input to image_extract module
    - default: "image_extract.bin"
  - -t --thumbnail w h
    - specify maximum width and height
    - If omitted images are not resized
  - -l store in little endian
    - default: big endian
  - file(s)
    - input image files
    - png, jpeg, ...

