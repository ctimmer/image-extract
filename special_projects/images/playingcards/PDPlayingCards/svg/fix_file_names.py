#
from pathlib import Path
import shutil

DEBUG = False

source_glob = "*.svg"
source_dir = Path ("./")
destination_dir = Path ("../")
copy_count = 0

for src_path in source_dir.glob(source_glob):
    print(src_path.name)
    dest_file = None
    file_name = src_path.stem
    parts = file_name.split ()
    if parts [1] == "of" :
        dest_file = parts[2][:1] \
                    + "_" + parts[0] \
                    + src_path.suffix
    elif parts [1] == "back" :
        dest_file = parts[1] \
                    + "_" + parts[2] \
                    + src_path.suffix
    elif parts [1] == "joker" :
        dest_file = parts[1] \
                    + "_" + parts[0] \
                    + src_path.suffix
    else :
        print ("???",file_name)
    if dest_file is not None :
        dest_path = destination_dir / dest_file
        if DEBUG :
            print (src_path, "to",dest_path)
        else :
            shutil.copy2 (src_path, dest_path)
        copy_count += 1

print ("images copied:", copy_count)
