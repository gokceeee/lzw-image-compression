from LZW import LZWCoding
import numpy as np
import basic_image_operations as bio
import os


class Level3:

    # create difference image and shift to uint16 range 0-510
    def _diff_off_u16(self, a):
        a = a.astype(int)  # Convert array to integer type
        r, c = a.shape  # Get image size
        d = np.zeros((r, c), dtype=int)  # Create empty difference array

        d[0,0] = a[0,0]
        d[0,1:] = a[0,1:] - a[0,:-1] # Compute horizontal differences for first row
        d[1:,0] = a[1:,0] - a[:-1,0] # vertical diff for first row

        for i in range(1, r): # Compute horizontal diff for the rest
            for j in range(1, c):
                d[i,j] = a[i,j] - a[i,j-1]

        return (d + 255).astype(np.uint16)

    # inverse difference to restore original image
    def _inv_diff(self, d_off):
        d = d_off.astype(int) - 255 # Remove offset and convert to int
        r, c = d.shape # Get image size
        out = np.zeros((r, c), dtype=int)

        out[0,0] = d[0,0]

        for j in range(1, c):  # Restore first row
            out[0,j] = out[0,j-1] + d[0,j]

        for i in range(1, r):
            out[i,0] = out[i-1,0] + d[i,0]
            for j in range(1, c):
                out[i,j] = out[i,j-1] + d[i,j]

        return out.astype(np.uint8)

    # uint16 array -> latin-1 string
    def _u16_to_text(self, arr_u16):
        by = bytearray()

        for v in arr_u16.flatten(): # Split each uint16 value into two bytes
            by.append((v >> 8) & 255)
            by.append(v & 255)

        return bytes(by).decode("latin-1")

    # string -> uint16 array
    def _text_to_u16(self, text, shape):
        raw = text.encode("latin-1")
        vals = [(raw[i] << 8) | raw[i+1] for i in range(0, len(raw), 2)]
        return np.array(vals, dtype=np.uint16).reshape(shape)

    # pack LZW codes to bytes
    def _pack(self, lzw, codes):
        b = lzw.int_list_to_binary_string(codes)
        b = lzw.add_code_length_info(b)
        b = lzw.pad_encoded_data(b)
        return bytes(lzw.get_byte_array(b))

    # unpack bytes to LZW codes
    def _unpack(self, lzw, payload):
        bit = "".join(bin(x)[2:].rjust(8, "0") for x in payload)
        bit = lzw.remove_padding(bit)
        bit = lzw.extract_code_length_info(bit)
        return lzw.binary_string_to_int_list(bit)

    def compress(self, image_path, bin_path):
        # read image and convert to grayscale
        img = bio.read_image_from_file(image_path)
        gray = bio.color_to_gray(img)
        a = bio.PIL_to_np(gray)

        r, c = a.shape

        # difference + convert to text
        text = self._u16_to_text(self._diff_off_u16(a))

        # LZW encode
        lzw = LZWCoding("d", "text")
        codes = lzw.encode(text)
        payload = self._pack(lzw, codes)

        # save: rows + cols + compressed data
        with open(bin_path, "wb") as f:
            f.write(r.to_bytes(4, "big"))
            f.write(c.to_bytes(4, "big"))
            f.write(payload)

    def decompress(self, bin_path, out_path):
        # read header + payload
        with open(bin_path, "rb") as f:
            r = int.from_bytes(f.read(4), "big")
            c = int.from_bytes(f.read(4), "big")
            payload = f.read()

        # LZW decode
        lzw = LZWCoding("d", "text")
        codes = self._unpack(lzw, payload)
        text = lzw.decode(codes)

        # convert text back to shifted difference array
        d_off = self._text_to_u16(text, (r, c))
        restored = self._inv_diff(d_off) # reconstruct original grayscale image

        # save restored image
        bio.write_image_to_file(bio.np_to_PIL(restored), out_path)


def run_level3_compress(path):

    base = os.path.splitext(path)[0]
    comp = base + "_L3.bin"

    obj = Level3()
    obj.compress(path, comp)

    input_size = os.path.getsize(path)
    compressed_size = os.path.getsize(comp)

    ratio = compressed_size / input_size if input_size > 0 else 0
    gain = (1 - ratio) * 100 if input_size > 0 else 0

    info = {
        "entropy": "-",
        "avg_code": "-",
        "ratio": round(ratio, 4),
        "gain": round(gain, 2),
        "input_size": input_size,
        "compressed_size": compressed_size,
        "same_image": "N/A"
    }

    return comp, info


def run_level3_decompress(path):

    base = os.path.splitext(path)[0]

    if base.endswith("_L3"):
        original_base = base[:-3]
    else:
        original_base = base

    out = original_base + "_restored_L3.bmp"

    obj = Level3()
    obj.decompress(path, out)

    same = "-"
    original_image_path = original_base + ".bmp"

    if os.path.exists(original_image_path): #compare w org
        try:
            original_img = bio.read_image_from_file(original_image_path)
            original_gray = bio.color_to_gray(original_img)
            original_arr = bio.PIL_to_np(original_gray)

            restored_img = bio.read_image_from_file(out)
            restored_arr = bio.PIL_to_np(restored_img)

            same = np.array_equal(original_arr, restored_arr)
        except:
            same = "-"

    info = {
        "entropy": "-",
        "avg_code": "-",
        "ratio": "-",
        "gain": "-",
        "input_size": os.path.getsize(path),
        "compressed_size": os.path.getsize(out),
        "same_image": same
    }

    return out, info