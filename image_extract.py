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
# Cheap Yellow Display - ImageExtract demo
#
import gc
import json

class ImageExtract :
    """Provides simple access to raw images.

    Attributes:
        image_file (file): Raw image file.
        image_config (dict): Raw image parameters.
        count (int): Number of images in the file.
        image_default_index (int): Index of returned image on not found.
    """
    buffer = None             # allocated bytearray for image readinto
    buffer_view = None        # memory_view for partial reads
    buffer_image_length = 0   # no image loaded
    buffer_image_index = None

    def __init__ (self ,
                  image_file_name : str = None
                  ) :
        """ Initializes attributes and image_file (optional)

        Args:
            images_file_name (optional) file containing raw images
        """
        #print ("ImageExtract : __init__")
        
        self.image_file = None
        self.image_config = None
        self.image_count = 0
        self.image_default_index = None
        self.image_error = None, None, None   # img, width, height
        self.initialize_image_file (image_file_name)

    def allocate_buffer (self,
                         buffer_size) :
        """Allocates bytearray buffer, increases buffuer size if needed

        Args:
            buffer_size - minimum buffer size needed
                buffer size will not be reduced.
        """
        if ImageExtract.buffer is not None :
            if buffer_size <= len (ImageExtract.buffer) :
                return buffer_size     # Nothing changed
            ImageExtract.buffer_view = None
            ImageExtract.buffer = None
            gc.collect ()    # attemp to reclaim memory
        ImageExtract.buffer = bytearray (buffer_size)
        ImageExtract.buffer_view = memoryview (ImageExtract.buffer)
        ImageExtract.buffer_image_length = 0
        ImageExtract.buffer_image_index = None
        return buffer_size

    def initialize_image_file (self ,
                                image_file_name : str) :
        """Reads raw image file and initializes image parameters
        
        Args:
            image_file_name: raw images file
        
        Returns:
            Raw image count if successful
            None failure

        """
        self.image_file = None
        self.image_config = None
        self.image_count = 0
        if image_file_name is None :
            return
        l_max = 0
        try :
            self.image_file = open (image_file_name, "rb")
            position = self.image_file.read (10)
            if len (position) < 10 :
                pass                  # TODO: Handle this error
            config_seek = int (position)
            self.image_file.seek (config_seek)
            params = self.image_file.read ().decode ()
            self.image_config = json.loads (params)
        except Exception as e :
            print ("initialize_image_file:", image_file_name)
            print ("initialize_image_file:", e)
            return

        self.image_count = self.image_config ["count"]
        for _, image_data in enumerate (self.image_config ["images"]) :
            if image_data ["l"] > l_max :
                l_max = image_data ["l"]
        self.image_config ["l_max"] = l_max
        self.allocate_buffer (l_max)
        return self.image_count

    def rename_id (self ,
                    old_id : str ,
                    new_id : str ,
                    delete_old_id : bool = True) :
        """Adds new image id

        Args:
            old_id: Existing id
            new_id: New id to be added
            delete_old_id: True deletes old id entry
        """
        if old_id not in self.image_config ["image_ids"] :
            print ("missing:", old_id)
            return None
        self.image_config ["image_ids"][new_id] \
            = self.image_config ["image_ids"][old_id]
        if delete_old_id :
            del self.image_config ["image_ids"][old_id]
        return self.image_config ["image_ids"][new_id] # return index
    def rename_index (self ,
                        image_idx : int ,
                        new_id : str) :
        if image_idx < 0 \
        or image_idx >= self.image_count :
            return None
        self.image_config ["image_ids"][new_id] = image_idx
        return self.image_config ["image_ids"][new_id] # return index

    def get_image_data (self ,
                        image_idx : int) :
        #print ("get_image_data")
        if image_idx < 0 \
        or image_idx >= self.image_count :
            return None
        return self.image_config ["images"][image_idx].copy()
    
    def get_image (self ,
                   image_idx : int ,
                   no_default_image = False) :
        #print ("get_image")
        image_data = self.get_image_data (image_idx)
        if image_data is None :
            if no_default_image :
                return self.image_error
            return self.get_default_image ()
        #
        img_length = image_data ["l"]
        self.image_file.seek (image_data ["pos"])
        read_length = self.image_file.readinto (ImageExtract.buffer_view [:img_length])
        ImageExtract.buffer_image_length = img_length
        ImageExtract.buffer_image_index = image_idx
        return ImageExtract.buffer_view [:image_data ["l"]], \
                                        image_data ["w"], \
                                        image_data ["h"]

    def change_image_colors (self, color_dict) :
        """Change the buffer colors

        Args :
            color_dict format (rgb565) :
                {
                color1 : newcolor1 ,
                color2 : newcolor2 ,
                color3 : newcolor3 ,
                ...
                color_n : newcolor_n ,
                }
        """
        if ImageExtract.buffer_view is None :
            return None
        #
        img = ImageExtract.buffer
        length = len (ImageExtract.buffer_view) // 2 # 16 bit
        for img_idx in range (0, length, 2) :
            buffer_color = (img [img_idx] << 8) | img [img_idx+1]
            if buffer_color in color_dict :
                new_color = color_dict [buffer_color]
                img [img_idx] = (new_color & 0xff00) >> 8
                img [img_idx + 1] = new_color & 0xff
        #
        return ImageExtract.buffer_view

    def rotate_image_180 (self) :
        """Rotate the buffer image 180 degrees
        Args: none
        
        Returns:
            buffer image - For displaying
            width - image width
            height - image height
        """
        if ImageExtract.buffer_view is None :
            return self.image_error
        img = ImageExtract.buffer      # bytearray buffer
        image_data = self.image_config ["images"] [ImageExtract.buffer_image_index]
        pixel_temp = bytearray (2)     # bytes per pixel
        top_pixel_idx = 0              # first pixel
        bot_pixel_idx = len (ImageExtract.buffer_view) - 2  # last pixel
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
        #
        return ImageExtract.buffer_view [:image_data ["l"]], \
                                        image_data ["w"], \
                                        image_data ["h"]

    def center_image (self, width, height) :
        """Center buffer image in width,height display field
        Args:
            width: width of display field.
            height: height if display field.
            
        Returns:
            x_offset - Offset required to center image horizontially
            y_offset - Offset required to center image vertically
        """
        if ImageExtract.buffer_image_index is None :
            return None, None
        image_data = self.get_image_data (ImageExtract.buffer_image_index)
        if image_data is None :
            return None, None
        x_offset = 0
        y_offset = 0
        if image_data ["w"] < width :
            x_offset = (width - image_data ["w"]) // 2
        if image_data ["h"] < height :
            y_offset = (height - image_data ["h"]) // 2
        return x_offset, y_offset

    def get_image_id (self,
                        image_id : str) :
        if image_id not in self.image_config ["image_ids"] :
            return self.get_default_image ()
        return self.get_image (self.image_config ["image_ids"][image_id])

    def set_default_image (self,
                           image_index : int) :
        image_data = self.get_image_data (image_index)
        if image_data is None :
            return None
        self.image_default_index = image_index
        return image_data
    def set_default_image_id (self,
                              image_id : str) :
        if image_id not in self.image_config ["image_ids"] :
            return self.image_error
        return self.set_default_image (self.image_config ["image_ids"][image_id])

    def get_image_id_index (self, image_id : str) :
        if image_id in self.image_config ["image_ids"] :
            return self.image_config [image_id]
        return None

    def get_default_image (self) :
        if self.image_default_index is None :
            return self.image_error
        return self.get_image (self.image_default_index, no_default_image = True)

    def __getitem__ (self, key) :
        """Returns raw image of key
        
        Args:
            key:
                if key is an integer self.get_image is called
                if key as a string self.get_image_id is called
        
        Returns:
            (image, width, height) if successful
            None failure

        """
        if isinstance (key, str) :
            return self.get_image_id (key)  # image id
        elif isinstance (key, int) :
            return self.get_image (key)     # image index
        return self.image_error

    def show (self) :
        for _, (img_id, image_idx) in enumerate (self.image_config ["image_ids"].items ()) :
            print (img_id, image_idx)
            image_data = self.get_image_data (image_idx)
            length = image_data ["l"]
            width = image_data ["w"]
            height = image_data ["h"]
            print (f"  {length} {width} {height}")

    def shut_down (self) :
        if self.image_file is not None :
            self.image_file.close ()
        self.initialize_image_file (None)

# end ImageExtract
