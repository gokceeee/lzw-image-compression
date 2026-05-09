from image_tools import *
import csv


def compress(uncompressed):
    """Compress a string to a list of output symbols."""

    dict_size = 256
    dictionary = {chr(i): i for i in range(dict_size)}

    w = ""
    result = []
    for c in uncompressed:
        wc = w + c
        if wc in dictionary:
            w = wc
        else:
            result.append(dictionary[w])
            # Add wc to the dictionary.
            dictionary[wc] = dict_size
            dict_size += 1
            w = c

    # Output the code for w.
    if w:
        result.append(dictionary[w])
    return result


def lzw_table_out(data):
    dict_size = 256
    dictionary = {chr(i): i for i in range(dict_size)}

    table = []
    w = ""

    for k in data:
        if w == "":
            table.append(("NIL", k, "", "", ""))
            w = k
            continue

        wk = w + k

        if wk in dictionary:
            table.append((w, k, "", "", ""))
            w = wk
        else:
            code = dictionary[w]
            output = chr(code) if code < 256 else code

            table.append((w, k, output, dict_size, wk))

            dictionary[wk] = dict_size
            dict_size += 1
            w = k

    if w:
        code = dictionary[w]
        output = chr(code) if code < 256 else code
        table.append((w, "", output, "", ""))

    return table


def save_compress_table_csv(table, csv_path="level1_dict_compress.csv"):

    header = ["W", "k", "OUTPUT", "INDEX", "SYMBOL"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for row in table:
            writer.writerow(list(row))


# if __name__ == "__main__":
  #  data = "ABRAKADABRA"
   # table = lzw_table_out(data)
    # save_compress_table_csv(table, "../../ÖDEV1/level1_dict_compress.csv")

