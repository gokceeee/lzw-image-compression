import numpy as np
import os, math
from collections import Counter
from PIL import Image
from LZW import LZWCoding
from image_operations_and_gui import pil_to_np, np_to_pil


class Level5:

    def list_to_text(self, values): # convert numbers to string
        return " ".join(map(str, values))

    def text_to_list(self, text):
        text = text.strip()
        if not text:
            return []
        return list(map(int, text.split()))

    def entropy_from_values(self, values):
        # calculate entropy
        n = len(values)
        counts = Counter(values)
        H = 0.0
        for c in counts.values():
            p = c / n
            H -= p * math.log2(p)

        return H

    def make_diff(self, arr):
        # create difference image to reduce redundancy
        arr = arr.astype(int)
        rows, cols = arr.shape
        diff = np.zeros((rows, cols), dtype=int)

        diff[0, 0] = arr[0, 0]

        for i in range(rows): #horizontal diff
            for j in range(1, cols):
                diff[i, j] = arr[i, j] - arr[i, j - 1]

        for i in range(1, rows): #vertical diff
            diff[i, 0] = arr[i, 0] - arr[i - 1, 0]

        return diff

    def restore_from_diff(self, diff):
        # restore image from difference values
        rows, cols = diff.shape
        arr = np.zeros((rows, cols), dtype=int)

        arr[0, 0] = diff[0, 0]

        for i in range(1, rows): #first column
            arr[i, 0] = arr[i - 1, 0] + diff[i, 0]

        for i in range(rows):
            for j in range(1, cols):
                arr[i, j] = arr[i, j - 1] + diff[i, j]

        return np.clip(arr, 0, 255).astype(np.uint8)

    def compress(self, image_path, bin_path):
        # read image as RGB
        img = Image.open(image_path).convert("RGB")
        arr = pil_to_np(img)

        rows, cols, _ = arr.shape
        raw_size = rows * cols * 3

        # open binary file for writing
        with open(bin_path, "wb") as f:
            f.write(rows.to_bytes(4, "big"))
            f.write(cols.to_bytes(4, "big"))

            entropies = []

            # process each RGB channel separately
            for ch in range(3):
                channel = arr[:, :, ch]
                diff = self.make_diff(channel) #diff coding
                diff_flat = diff.flatten().tolist() #flatten to 1D

                entropies.append(self.entropy_from_values(diff_flat))
                diff_text = self.list_to_text(diff_flat)

                lzw = LZWCoding(f"channel_{ch}", "image")
                codes = lzw.encode(diff_text)

                bits = lzw.int_list_to_binary_string(codes) # convert codes → binary string
                bits = lzw.add_code_length_info(bits)
                bits = lzw.pad_encoded_data(bits) # add padding to make full bytes
                payload = bytes(lzw.get_byte_array(bits)) #conver to bytes

                #Write size + payload
                f.write(len(payload).to_bytes(4, "big"))
                f.write(payload)

        compressed_size = os.path.getsize(bin_path)
        avg_code_len = (compressed_size * 8) / raw_size if raw_size > 0 else 0

        info = {
            "entropy": round(sum(entropies) / 3, 4) if entropies else 0,
            "avg_code": round(avg_code_len, 4),
            "ratio": round(compressed_size / raw_size, 4) if raw_size > 0 else 0,
            "gain": round((1 - (compressed_size / raw_size)) * 100, 2) if raw_size > 0 else 0,
            "input_size": raw_size,
            "compressed_size": compressed_size,
            "same_image": "N/A"
        }

        return info

    def decompress(self, bin_path, out_path):
        # read compressed file
        with open(bin_path, "rb") as f:
            rows = int.from_bytes(f.read(4), "big")
            cols = int.from_bytes(f.read(4), "big")
            restored_channels = []

            for ch in range(3):
                size = int.from_bytes(f.read(4), "big") # read payload
                payload = f.read(size)
                lzw = LZWCoding("temp", "image")

                 #bytes to bit string
                bit_str = "".join(bin(b)[2:].rjust(8, "0") for b in payload)
                bit_str = lzw.remove_padding(bit_str)
                bit_str = lzw.extract_code_length_info(bit_str)

                codes = lzw.binary_string_to_int_list(bit_str) #bit string to codes
                decoded_text = lzw.decode(codes)

                diff_list = self.text_to_list(decoded_text) #text to list
                # Restore image from diff
                diff_arr = np.array(diff_list, dtype=int).reshape((rows, cols))
                restored = self.restore_from_diff(diff_arr)
                restored_channels.append(restored)

        final_arr = np.stack(restored_channels, axis=2)# merge RGB channels
        out_img = np_to_pil(final_arr)
        out_img.save(out_path)

    def compare(self, original, restored):
        # compare images
        a = pil_to_np(Image.open(original).convert("RGB"))
        b = pil_to_np(Image.open(restored).convert("RGB"))
        return np.array_equal(a, b)


def run_level5_compress(path):
    #output name
    base = os.path.splitext(path)[0]
    comp = base + "_L5.bin"

    obj = Level5()
    info = obj.compress(path, comp)

    return comp, info


def run_level5_decompress(path):
    # build output name
    base = os.path.splitext(path)[0]
    if base.endswith("_L5"):
        original_base = base[:-3]
    else:
        original_base = base

    out = original_base + "_restored_L5.bmp"

    # decompress
    obj = Level5()
    obj.decompress(path, out)

    same = "-"
    original_image_path = original_base + ".bmp"

    if os.path.exists(original_image_path):
        try:
            same = obj.compare(original_image_path, out)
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