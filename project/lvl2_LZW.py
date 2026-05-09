import numpy as np
import os, math
from collections import Counter
from LZW import LZWCoding
from basic_image_operations import read_image_from_file, color_to_gray, PIL_to_np, np_to_PIL


def Level2(image_path):
    # convert image to grayscale and numpy array
    input_name = os.path.splitext(image_path)[0]
    img = read_image_from_file(image_path)
    gray_img = color_to_gray(img)
    arr = PIL_to_np(gray_img)
    rows, cols = arr.shape

    # pixels to text
    flat_pixels = "".join(map(chr, arr.flatten()))

    # compress
    lzw = LZWCoding(input_name, "image")
    codes = lzw.encode(flat_pixels)
    # convert codes to binary format
    bit_str = lzw.int_list_to_binary_string(codes)
    bit_str = lzw.add_code_length_info(bit_str)
    padded_bits = lzw.pad_encoded_data(bit_str)
    byte_array = lzw.get_byte_array(padded_bits)

    # save compressed file
    comp_path = input_name + "_L2.bin"

  # Save rows, cols, and compressed data into binary file
    with open(comp_path, "wb") as f:
        #save dimensions and compressed data
        f.write(rows.to_bytes(4, "big"))
        f.write(cols.to_bytes(4, "big"))
        f.write(bytes(byte_array))

    # metrics
    comp_size = os.path.getsize(comp_path)
    orig_size = rows * cols
    cr = comp_size / orig_size if orig_size > 0 else 0

    counts = Counter(arr.flatten())
    n = len(arr.flatten())
    entropy = -sum((v / n) * math.log2(v / n) for v in counts.values()) if n > 0 else 0
    avg_code_length = (len(codes) * lzw.codelength) / n if n > 0 else 0

    # Open compressed file for decompression
    with open(comp_path, "rb") as f:
        r_new = int.from_bytes(f.read(4), "big") #row
        c_new = int.from_bytes(f.read(4), "big") #column
        data = f.read()

    #convert bytes back to binary string
    bit_str_raw = "".join(bin(b)[2:].rjust(8, "0") for b in data)
    #remove padding
    bit_str_clean = lzw.extract_code_length_info(lzw.remove_padding(bit_str_raw))
    restored_codes = lzw.binary_string_to_int_list(bit_str_clean) # Convert binary string back to code list
    decoded_pixels = lzw.decode(restored_codes) # Decode LZW codes back to pixel text

    # restore image
    res_arr = np.array([ord(c) for c in decoded_pixels], dtype=np.uint8).reshape((r_new, c_new))
    res_img = np_to_PIL(res_arr)
    out_path = input_name + "_restored_L2.bmp"
    res_img.save(out_path)

    # Check whether original and restored arrays are identical
    same = np.array_equal(arr, res_arr)

    info = {
        "entropy": round(entropy, 4),
        "avg_code": round(avg_code_length, 4),
        "ratio": round(cr, 4),
        "gain": round((1 - cr) * 100, 2),
        "input_size": orig_size,
        "compressed_size": comp_size,
        "same_image": same
    }

    return out_path, info


def run_level2_compress(image_path):
    # read and convert to gray
    input_name = os.path.splitext(image_path)[0] # Get file name without extension
    img = read_image_from_file(image_path) #read input img
    gray_img = color_to_gray(img) #make img grayscale
    arr = PIL_to_np(gray_img)  # Convert grayscale image to numpy array
    rows, cols = arr.shape   # Get image size

    # pixels to text
    flat_pixels = "".join(map(chr, arr.flatten()))

    # compress
    lzw = LZWCoding(input_name, "image")
    codes = lzw.encode(flat_pixels)  # Encode pixel data
    bit_str = lzw.int_list_to_binary_string(codes) # Convert code list to bina str
    bit_str = lzw.add_code_length_info(bit_str)
    padded_bits = lzw.pad_encoded_data(bit_str)
    byte_array = lzw.get_byte_array(padded_bits)  # Convert to bytes

    comp_path = input_name + "_L2.bin"

    # save compressed file and img size
    with open(comp_path, "wb") as f:
        f.write(rows.to_bytes(4, "big"))
        f.write(cols.to_bytes(4, "big"))
        f.write(bytes(byte_array))


    comp_size = os.path.getsize(comp_path) #comp file size
    orig_size = rows * cols
    cr = comp_size / orig_size if orig_size > 0 else 0 # Compute compression ratio

    counts = Counter(arr.flatten())  # Count pixel frequencies
    n = len(arr.flatten()) # Total number of pixels
    entropy = -sum((v / n) * math.log2(v / n) for v in counts.values()) if n > 0 else 0
    avg_code_length = (len(codes) * lzw.codelength) / n if n > 0 else 0

    info = {
        "entropy": round(entropy, 4),
        "avg_code": round(avg_code_length, 4),
        "ratio": round(cr, 4),
        "gain": round((1 - cr) * 100, 2),
        "input_size": orig_size,
        "compressed_size": comp_size,
        "same_image": "N/A"
    }

    return comp_path, info


def run_level2_decompress(bin_path):
    # output name
    base = os.path.splitext(bin_path)[0]
    if base.endswith("_L2"):
        original_base = base[:-3]
    else:
        original_base = base

    out_path = original_base + "_restored_L2.bmp"

    # read compressed file
    lzw = LZWCoding("temp", "image")
    with open(bin_path, "rb") as f:
        rows = int.from_bytes(f.read(4), "big")
        cols = int.from_bytes(f.read(4), "big")
        data = f.read()

    # decode
    bit_str_raw = "".join(bin(b)[2:].rjust(8, "0") for b in data)
    bit_str_clean = lzw.extract_code_length_info(lzw.remove_padding(bit_str_raw))   # Remove padding and recover clean code data
    restored_codes = lzw.binary_string_to_int_list(bit_str_clean)  # Convert binary string back to code list
    decoded_pixels = lzw.decode(restored_codes)

    # save restored image
    res_arr = np.array([ord(c) for c in decoded_pixels], dtype=np.uint8).reshape((rows, cols))  # Convert decoded text back to grayscale array
    res_img = np_to_PIL(res_arr)  # Convert array back to image
    res_img.save(out_path)

    same = "-"
    original_image_path = original_base + ".bmp"

    if os.path.exists(original_image_path):  # Compare with original image
        try:
            original_img = read_image_from_file(original_image_path)
            original_gray = color_to_gray(original_img)
            original_arr = PIL_to_np(original_gray)
            same = np.array_equal(original_arr, res_arr)
        except:
            same = "-"

    info = {
        "entropy": "-",
        "avg_code": "-",
        "ratio": "-",
        "gain": "-",
        "input_size": os.path.getsize(bin_path),
        "compressed_size": os.path.getsize(out_path),
        "same_image": same
    }

    return out_path, info


# if __name__ == "__main__":
#     input_name = "thumbs_up"
#     run_level2(input_name + ".bmp")