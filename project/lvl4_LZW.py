import numpy as np
import os, math
from collections import Counter
from PIL import Image
from LZW import LZWCoding
from image_operations_and_gui import pil_to_np, np_to_pil


class Level4:

    def export_pixels_to_txt(self, image_path, txt_path):
        # Convert img to grayscale and save pixel values to a text file
        img = Image.open(image_path)
        gray = img.convert("L")
        arr = pil_to_np(gray)

        with open(txt_path, "w") as f:
            f.write(" ".join(map(str, arr.flatten())))

    def compress(self, image_path, bin_path):
        # read RGB image
        img = Image.open(image_path).convert("RGB")
        arr = pil_to_np(img)

        # Get image size
        rows, cols, _ = arr.shape
        total_bytes = rows * cols * 3

        flat = arr.flatten().tolist()
        counts = Counter(flat)
        n = len(flat)
        entropy = -sum((v / n) * math.log2(v / n) for v in counts.values()) if n > 0 else 0

        # write compressed data into binary file
        with open(bin_path, "wb") as f:
            # Save image height and width first
            f.write(rows.to_bytes(4, "big"))
            f.write(cols.to_bytes(4, "big"))

            # Compress each RGB channel separately
            for ch in range(3):
                lzw = LZWCoding(f"channel_{ch}", "image")

                channel = arr[:, :, ch].flatten() # Take one channel and flatten it
                text = "".join(map(chr, channel)) # Turn pixel values into char
                codes = lzw.encode(text)

                bits = lzw.int_list_to_binary_string(codes)
                bits = lzw.add_code_length_info(bits)
                bits = lzw.pad_encoded_data(bits)
                payload = bytes(lzw.get_byte_array(bits))   # Convert bits to bytes

                f.write(len(payload).to_bytes(4, "big"))
                f.write(payload)

        compressed = os.path.getsize(bin_path)
        avg_len = (compressed * 8) / total_bytes if total_bytes > 0 else 0

        info = {
            "entropy": round(entropy, 4),
            "avg_code": round(avg_len, 4),
            "ratio": round(compressed / total_bytes, 4) if total_bytes > 0 else 0,
            "gain": round((1 - (compressed / total_bytes)) * 100, 2) if total_bytes > 0 else 0,
            "input_size": total_bytes,
            "compressed_size": compressed,
            "same_image": "N/A"
        }

        return info

    def decompress(self, bin_path, out_path):
        # read compressed file
        with open(bin_path, "rb") as f:
            # Read image height and width
            rows = int.from_bytes(f.read(4), "big")
            cols = int.from_bytes(f.read(4), "big")
            channels = []

            for ch in range(3): # Read and decode each RGB channel
                size = int.from_bytes(f.read(4), "big")
                payload = f.read(size)

                lzw = LZWCoding("temp", "image")
                # Turn bytes back into bit string
                bit_str = "".join(bin(b)[2:].rjust(8, "0") for b in payload)
                bit_str = lzw.remove_padding(bit_str)
                bit_str = lzw.extract_code_length_info(bit_str)
                codes = lzw.binary_string_to_int_list(bit_str)
                decoded = lzw.decode(codes)

                arr = np.fromiter( # Turn decoded characters back into pixel values
                    (ord(c) for c in decoded),
                    dtype=np.uint8,
                    count=rows * cols
                ).reshape(rows, cols)

                channels.append(arr)

        # merge RGB channels
        final = np.stack(channels, axis=2)
        img = np_to_pil(final)   # Convert numpy array to image and save it
        img.save(out_path)

    def compare(self, original, restored):
        # compare original and restored RGB images
        a = pil_to_np(Image.open(original).convert("RGB"))
        b = pil_to_np(Image.open(restored).convert("RGB"))
        return np.array_equal(a, b)


def run_level4_compress(path):
    # build output name
    base = os.path.splitext(path)[0]
    comp = base + "_L4.bin"

    # compress
    obj = Level4()
    info = obj.compress(path, comp)

    return comp, info


def run_level4_decompress(path):
    # build output name
    base = os.path.splitext(path)[0]
    if base.endswith("_L4"):
        original_base = base[:-3]
    else:
        original_base = base

    out = original_base + "_restored_L4.bmp"

    # decompress
    obj = Level4()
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