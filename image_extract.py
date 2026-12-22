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
import sys
import gc
import json
import time

class PixelState :
    def __init__ (self) :
        self.stdout = sys.stdout
        self.bit_array = None
        self.bit_array_size = None
        self.array_element_bits = 32
        self.width = None
        self.height = None
        self.size = None
        self.all_false = 0x00000000
        self.all_true = 0xffffffff
        #self.reset ()

    def init (self,
              width : int ,
              height : int ,
              state : bool = None) :
        self.width = width
        self.height = height
        init_state = self.all_false
        if state :
            init_state = self.all_true
        self.size = self.width * self.height
        self.bit_array_size = ((self.size + (self.array_element_bits - 1)) \
                                 // self.array_element_bits)
        self.bit_array = [init_state] * self.bit_array_size
        '''
        print ("w:", self.width ,
               "h:", self.height ,
               "s:", self.size ,
               "bas:", len (self.bit_array) 
               )
        '''
        return self.size

    def clear (self) :
        self.bit_array = None
        self.width = None
        self.height = None
        self.size = None

    def set_index_state (self,
                         index : int ,
                         state : bool) -> bool :
        array_idx = index >> 5      # index // 32
        bit_offset = index & 31     # index % 32
        array_value = self.bit_array [array_idx]
        #print (self.element_format (array_value, "el bef"))
        if state :
            change_pat = 1 << bit_offset
            #self.print (self.element_format (change_pat, "up pat"))
            array_value |= change_pat
        else :
            change_pat = 0xffffffff ^ (1 << bit_offset)
            #print (self.element_format (change_pat, "up pat"))
            array_value &= change_pat
        #print (self.element_format (array_value, "el aft"))
        self.bit_array [array_idx] = array_value
        return state
    def get_index_state (self, index : int) -> bool :
        #print ("gis:", index)
        array_idx = index >> 5      # index // 32
        bit_offset = index & 31    # index % 32
        return ((self.bit_array [array_idx] >> bit_offset) & 1) != 0

    def set_rc_state (self,
                      row : int ,
                      column : int ,
                      state : bool = True) :
        return self.set_index_state (self.rc_to_index (row, column), state)
    def get_rc_state (self, row, column) :
        return self.get_index_state (self.rc_to_index (row, column))
    def rc_to_index (self, row, column) :
        return (row * self.width) + column

    def get_first_state (self ,
                         state : bool = False ,
                         index : int = 0) :
        """ find first False/True value in self.bit_array
        Args:
            state: state (True/False) to find. default: False
            index: starting index. default: 0
        Returns:
            first bit index that matches state (success)
            None: failed to find matching state
        """
        if index >= self.size :
            return None
        test_elem = self.all_true
        test_value = 0x00              # default to False
        if state :
            test_elem = self.all_false
            test_value = 0x01          # First True
        start_idx = index >> 5         # index // 32
        bit_offset = index & 31        # index % 32
        #
        if bit_offset > 0 :
            array_value = self.bit_array [start_idx] >> bit_offset
            if state :
                if array_value == 0 :
                    start_idx += 1
                    bit_offset = 0
            else :
                mask = self.all_true >> bit_offset
                if array_value & (self.all_true >> bit_offset) != 0 :
                    start_idx += 1
                    bit_offset = 0
        #
        array_value = None
        for array_idx in range (start_idx, (self.bit_array_size)) :
            if self.bit_array [array_idx] != test_elem :
                array_value = self.bit_array [array_idx]
                break
        if array_value is None :
            return None
        array_value >>= bit_offset
        for bit_pos in range (bit_offset, 32) :
            if (array_value & 0x00000001) == test_value :
                break
            array_value >>= 1
        ret_index = (array_idx * 32) + bit_pos
        if ret_index >= self.size :
            return None
        return ret_index

    def element_format (self ,
                         element_value : int ,
                         name = "") :
        """ Format integer to bit: bbbbbbbb_bbbbbbbb_bbbbbbbb_bbbbbbbb
        Args:
            element_value: integer to be formatted
            name: optional text to be prepended to bit format
        """
        split_width = 8
        bits = f"{element_value:032b}"
        return_str = ""
        if len (name) > 0 :
            return_str = name + ": "
        for idx in range (0, 32, split_width) :
            if idx > 0 :
                return_str += "_"
            return_str += bits [idx:idx + split_width]
        return return_str

class PixelStateValidate (PixelState) :
    def __init__ (self) :
        super().__init__ ()

    def test_index (self ,
                    index : int) :
        if self.bit_array is None :
            raise RuntimeError("PixelState not initialized")
        if index < 0 \
        or index >= self.size :
            raise RuntimeError(f"Bit index ({index}) out of range")

    def test_rc (self ,
                 row : int ,
                 column : int) :
        if self.bit_array is None :
            raise RuntimeError("PixelState not initialized")
        if row < 0 \
        or row >= self.height \
        or column < 0 \
        or column >= self.width :
            raise RuntimeError("Row ({row}), Column ({column}) out of bounds")

    def init (self ,
              width : int ,
              height : int ,
              state : bool = None) :
        if width < 0 \
        or width > 500 \
        or height < 0 \
        or height > 500 :
            raise RuntimeError("Width ({width}), Height ({height}) out of bounds")
        return super().init (width, height, state)
    #
    def set_index_state (self ,
                         index : int ,
                         state : bool) -> bool :
        self.test_index (index)
        return super().set_index_state (index, state)
    def get_index_state (self, index : int) :
        self.test_index (index)
        return super().get_index_state (index)
    def set_rc_state (self ,
                      row : int ,
                      column : int ,
                      state : bool = True) :
        self.test_rc (row, column)
        return super().set_rc_state (row, column, state)
    def get_rc_state (self, row : int , column : int) :
        self.test_rc (row, column)
        return super().get_rc_state (row, column)
    def rc_to_index (self, row : int, column : int) :
        self.test_rc (row, column)
        return super().rc_to_index (row, column)

## end PixelState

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
    buffer_image_width = None
    buffer_image_height = None

    def __init__ (self ,
                  image_file_name : str = None ,
                  stdout = sys.stdout
                  ) :
        """ Initializes attributes and image_file (optional)

        Args:
            images_file_name (optional) file containing raw images
        """
        self.stdout = stdout
        #self.print ("ImageExtract : __init__")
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
            self.print ("initialize_image_file:", image_file_name)
            self.print ("initialize_image_file:", e)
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
            self.print ("missing:", old_id)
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
        #self.print ("get_image_data")
        if image_idx < 0 \
        or image_idx >= self.image_count :
            return None
        return self.image_config ["images"][image_idx].copy()
    
    def get_image (self ,
                   image_idx : int ,
                   no_default_image = False) :
        #self.print ("get_image")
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
        ImageExtract.buffer_image_width = image_data ["w"]
        ImageExtract.buffer_image_height = image_data ["h"]
        return ImageExtract.buffer_view [:image_data ["l"]], \
                                        ImageExtract.buffer_image_width , \
                                        ImageExtract.buffer_image_height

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
        for img_idx in range (0, ImageExtract.buffer_image_length, 2) :
            buffer_color = (img [img_idx] << 8) | img [img_idx+1]
            if buffer_color in color_dict :
                new_color = color_dict [buffer_color]
                img [img_idx] = (new_color & 0xff00) >> 8
                img [img_idx + 1] = new_color & 0xff
        #
        return ImageExtract.buffer_image_length

    def rotate_image_180 (self) :
        """Rotate the buffer image 180 degrees
        Args: none
        
        Returns:
            buffer image - For displaying
            width - rotated image width
            height - rotated image height
        """
        #self.print ("rotate_image_180:")
        if ImageExtract.buffer_view is None :
            return self.image_error
        img = ImageExtract.buffer      # bytearray buffer
        #image_data = self.image_config ["images"] [ImageExtract.buffer_image_index]
        pixel_temp = bytearray (2)     # bytes per pixel
        top_pixel_idx = 0              # first pixel
        bot_pixel_idx = ImageExtract.buffer_image_length - 2 # last pixel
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
        return ImageExtract.buffer_view [:ImageExtract.buffer_image_length] , \
                                        ImageExtract.buffer_image_width , \
                                        ImageExtract.buffer_image_height

    def rotate_image_90 (self,
                           minus_90 : bool = False) :
        """Rotate buffer image 90/-90 degrees
        Args:
            minus_90: True rotate image -90 degrees. Default: False
        Returns:
            image, width, length
        """
        #self.print ("rotate_image_90:", minus_90)
        if ImageExtract.buffer_view is None :
            return self.image_error
        img = ImageExtract.buffer      # bytearray buffer
        #image_data = self.image_config ["images"] [ImageExtract.buffer_image_index]
        src_width = ImageExtract.buffer_image_width
        src_height = ImageExtract.buffer_image_height
        dest_width = src_height
        dest_height = src_width
        if src_width <= 1 \
        or src_height <= 1 :
            ImageExtract.buffer_image_width = dest_width
            ImageExtract.buffer_image_height = dest_height
            return ImageExtract.buffer_view [:ImageExtract.buffer_image_length], \
                                            ImageExtract.buffer_image_width , \
                                            ImageExtract.buffer_image_height
        #self.print (f"src:{src_width},{src_height} dest:{dest_width},{dest_height}")
        pixel_bytes = 2
        pixel_state = PixelState ()
        pixel_state.init (src_width, src_height)
        size = src_width * src_height
        #
        update_idx = 0         # pixel_state.get_first_state (False)
        update_count = 0
        pixel_hold = bytearray (pixel_bytes * 2)  # 2 entries
        while update_idx is not None :
            src_idx = update_idx
            pixel_hold [0] = img [update_idx]      # src pixel to hold
            pixel_hold [1] = img [update_idx + 1]
            while True :
                #
                old_col = (src_idx // pixel_bytes) % src_width
                old_row = (src_idx // pixel_bytes) // src_width
                #self.print ("# src_idx:", src_idx, "old:", "c:", old_col, "r:", old_row)
                if minus_90 :
                    new_col = old_row
                    new_row = (src_width - 1) - old_col
                else :
                    new_col = (src_height - 1) - old_row
                    new_row = old_col
                dest_idx = ((new_row * dest_width) + new_col) * pixel_bytes
                dest_state_idx = dest_idx // pixel_bytes
                #
                if pixel_state.get_index_state (dest_state_idx) :
                    break
                ## self.print ("src_idx, dest_idx", src_idx, dest_idx)
                pixel_hold [2] = img [dest_idx]      # save dest pixel
                pixel_hold [3] = img [dest_idx + 1]
                img [dest_idx] = pixel_hold [0]      # update dest pixel
                img [dest_idx + 1] = pixel_hold [1]
                update_count += 1
                pixel_state.set_index_state (dest_state_idx, True)
                #
                src_idx = dest_idx
                pixel_hold [0] = pixel_hold [2]      # dest pixel to src
                pixel_hold [1] = pixel_hold [3]
            #
            if update_count >= size :
                break         # All done
            #pixel_state.set_index_state (update_idx, True)
            update_idx = pixel_state.get_first_state (False, (update_idx) // 2)
            if update_idx is not None :
                update_idx *= pixel_bytes
        pixel_state.clear ()
        ImageExtract.buffer_image_width = dest_width
        ImageExtract.buffer_image_height = dest_height
        return ImageExtract.buffer_view [:ImageExtract.buffer_image_length], \
                                        ImageExtract.buffer_image_width , \
                                        ImageExtract.buffer_image_height

    def rotate_image (self, degrees) :
        """ Rotate buffer image
        Args:
            degrees: values 0, 90, 180, 270, -90
        """
        if degrees == 180 :
            return self.rotate_image_180 ()
        elif degrees == 90 :
            return self.rotate_image_90 ()
        elif degrees == 270 \
        or degrees == -90 :
            return self.rotate_image_90 (minus_90 = True)
        elif degrees == 0 :
            #image_data = self.image_config ["images"] [ImageExtract.buffer_image_index]
            return ImageExtract.buffer_view [:ImageExtract.buffer_image_length] , \
                                            ImageExtract.buffer_image_width , \
                                            ImageExtract.buffer_image_height
        #
        return self.image_error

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
        #image_data = self.get_image_data (ImageExtract.buffer_image_index)
        if ImageExtract.buffer_view is None :
            return None, None
        x_offset = 0
        y_offset = 0
        if ImageExtract.buffer_image_width < width :
            x_offset = (width - ImageExtract.buffer_image_width) // 2
        if ImageExtract.buffer_image_height < height :
            y_offset = (height - ImageExtract.buffer_image_height) // 2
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
            self.print (img_id, image_idx)
            image_data = self.get_image_data (image_idx)
            length = image_data ["l"]
            width = image_data ["w"]
            height = image_data ["h"]
            self.print (f"  {length} {width} {height}")

    def shut_down (self) :
        if self.image_file is not None :
            self.image_file.close ()
        self.initialize_image_file (None)
        #if self.stdout is not None :
        #    self.stdout.close ()

    def print (self, *args, **kwargs) :
        """ Internal print function, alloows output to file
        Args:
            Standard print argments
            "file": overrides output to self.stdout
        """
        if self.stdout is None :
            return
        if "file" not in kwargs :
            kwargs ["file"] = self.stdout
        print (*args, **kwargs)

# end ImageExtract
