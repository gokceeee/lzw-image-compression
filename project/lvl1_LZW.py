import os
import csv
from LZW import LZWCoding


def level1_lzw_compress_table(text):
    dict_size = 256
    dictionary = {chr(i): i for i in range(dict_size)}

    table = []
    w = ""

    for k in text:
        if w == "":
            table.append(("NIL", k, "", "", ""))
            w = k
            continue

        wk = w + k

        if wk in dictionary:
            table.append((w, k, "", "", ""))
            w = wk
        else:
            output = dictionary[w]
            table.append((w, k, output, dict_size, wk))
            dictionary[wk] = dict_size
            dict_size += 1
            w = k

    if w:
        table.append((w, "", dictionary[w], "", ""))

    return table


def level1_lzw_decompress_table(codes):
    # Empty input case
    if not codes:
        return []

    #reverse ASCII dictionary
    dict_size = 256
    dictionary = {i: chr(i) for i in range(dict_size)}

    codes = list(codes)
    table = []

    first = codes.pop(0)
    w = dictionary[first]
    table.append(("FIRST", first, w, "", ""))

    for k in codes:
        if k in dictionary: #code already exists
            entry = dictionary[k]
        elif k == dict_size: #code equals next dictionary index
            entry = w + w[0]
        else: ## Invalid compressed data
            raise ValueError("Bad compressed k")

        new_symbol = w + entry[0]
        table.append((w, k, entry, dict_size, new_symbol))

        dictionary[dict_size] = new_symbol
        dict_size += 1
        w = entry

    return table


def save_level1_csv(table, path, header):
    # Save table rows into a CSV file
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(table)


def _safe_ratio(a, b):
    # Avoid division by zero
    return round(a / b, 4) if b > 0 else "-"


def _safe_gain(input_size, compressed_size):
    return round((1 - compressed_size / input_size) * 100, 2) if input_size > 0 else "-"


def run_level1_compress(text_path):
    # Lvl 1 only accepts text files
    if not text_path.lower().endswith(".txt"):
        raise ValueError("Level 1 needs txt file")

    # Get current script folder and file base name
    current_dir = os.path.dirname(os.path.realpath(__file__))
    base = os.path.splitext(os.path.basename(text_path))[0]
    local_txt = os.path.join(current_dir, base + ".txt")

    # Read original text file
    with open(text_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Copy text into local folder bcz LZWcoding works from its own folder
    with open(local_txt, "w", encoding="utf-8") as f:
        f.write(text)

    # Build compression table and save it as CSV
    table = level1_lzw_compress_table(text)
    csv_path = os.path.join(current_dir, "level1_dict_compress.csv")
    save_level1_csv(table, csv_path, ["W", "k", "OUTPUT", "INDEX", "SYMBOL"])

    #create compressed binary file
    lzw = LZWCoding(base, "text")
    bin_path = lzw.compress_text_file()

    # Measure file sizes
    input_size = os.path.getsize(text_path) if os.path.exists(text_path) else 0
    compressed_size = os.path.getsize(bin_path) if os.path.exists(bin_path) else 0

    info = {
        "entropy": "-",
        "avg_code": "-",
        "ratio": _safe_ratio(compressed_size, input_size),
        "gain": _safe_gain(input_size, compressed_size),
        "input_size": input_size,
        "compressed_size": compressed_size,
        "same_image": "-"
    }

    return bin_path, info


def run_level1_decompress(bin_path):
    # Level 1 only accepts binary files
    if not bin_path.lower().endswith(".bin"):
        raise ValueError("Level 1 needs bin file")


    # Get current script folder and compressed file name
    current_dir = os.path.dirname(os.path.realpath(__file__))
    bin_name = os.path.basename(bin_path)

    # Recover base name from possible suffixes
    base = os.path.splitext(bin_name)[0]
    if base.endswith("_compressed"):
        base = base[:-11]
    elif base.endswith("_L1"):
        base = base[:-3]

    # Copy bin file into local folder because LZWCoding expects local files
    local_bin = os.path.join(current_dir, os.path.basename(bin_path))
    if os.path.abspath(bin_path) != os.path.abspath(local_bin):
        with open(bin_path, "rb") as src, open(local_bin, "wb") as dst:
            dst.write(src.read())

    # Decompress with teacher's LZW class
    lzw = LZWCoding(base, "text")
    restored_path = lzw.decompress_text_file()

    # For decompression table, read original/restored text and re-encode it
    txt_path = os.path.join(current_dir, base + ".txt")
    if os.path.exists(txt_path):
        with open(txt_path, "r", encoding="utf-8") as f:
            original_text = f.read()
    else:
        with open(restored_path, "r", encoding="utf-8") as f:
            original_text = f.read()

    # Recreate code list for table generation
    codes = lzw.encode(original_text)
    table = level1_lzw_decompress_table(codes)

    # Save decompression table as CSV
    csv_path = os.path.join(current_dir, "level1_dict_decompress.csv")
    save_level1_csv(table, csv_path, ["W(prev)", "k", "ENTRY", "INDEX", "SYMBOL"])

    # Measure sizes
    input_size = os.path.getsize(bin_path) if os.path.exists(bin_path) else 0
    output_size = os.path.getsize(restored_path) if os.path.exists(restored_path) else 0

    info = {
        "entropy": "-",
        "avg_code": "-",
        "ratio": "-",
        "gain": "-",
        "input_size": input_size,
        "compressed_size": output_size,
        "same_image": "-"
    }

    return restored_path, info