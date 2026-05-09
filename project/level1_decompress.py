import csv
from io import StringIO


def decompress(compressed):
    """Decompress a list of output ks to a string."""

    dict_size = 256
    dictionary = {i: chr(i) for i in range(dict_size)}

    result = StringIO()
    w = chr(compressed.pop(0))
    result.write(w)
    for k in compressed:
        if k in dictionary:
            entry = dictionary[k]
        elif k == dict_size:
            entry = w + w[0]
        else:
            raise ValueError('Bad compressed k: %s' % k)
        result.write(entry)


        dictionary[dict_size] = w + entry[0]
        dict_size += 1

        w = entry
    return result.getvalue()


def lzw_table_out_decompress(compressed):

    dict_size = 256
    dictionary = {i: chr(i) for i in range(dict_size)}

    comp = list(compressed)
    table = []

    first = comp.pop(0)
    w = dictionary[first]

    table.append(("FIRST", "", w, "", ""))

    for k in comp:
        if k in dictionary:
            entry = dictionary[k]
        elif k == dict_size:
            entry = w + w[0]
        else:
            raise ValueError('Bad compressed k: %s' % k)

        new_symbol = w + entry[0]
        new_index = dict_size

        table.append((k, w, entry, new_index, new_symbol))

        dictionary[dict_size] = new_symbol
        dict_size += 1

        w = entry

    return table


def save_decompress_table_csv(table, csv_path="level1_dict_decompress.csv"):
    header = ["k", "W(prev)", "ENTRY", "INDEX", "SYMBOL"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for row in table:
            writer.writerow(list(row))


if __name__ == "__main__":
    data = "ABRAKADABRA"

    def _compress_for_demo(uncompressed):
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
                dictionary[wc] = dict_size
                dict_size += 1
                w = c
        if w:
            result.append(dictionary[w])
        return result

    codes = _compress_for_demo(data)

    table = lzw_table_out_decompress(codes)
    save_decompress_table_csv(table, "../ÖDEV1/level1_dict_decompress.csv")
