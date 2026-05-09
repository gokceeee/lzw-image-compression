def compress(uncompressed):
    """Compress a string to a list of output symbols."""

    # Build the dictionary.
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


def decompress(compressed):
    """Decompress a list of output ks to a string."""
    from io import StringIO

    # Build the dictionary.
    dict_size = 256
    dictionary = {i: chr(i) for i in range(dict_size)}

    # use StringIO, otherwise this becomes O(N^2)
    # due to string concatenation in a loop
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

        # Add w+entry[0] to the dictionary.
        dictionary[dict_size] = w + entry[0]
        dict_size += 1

        w = entry
    return result.getvalue()


#table compression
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

# How to use:
data = "ABRAKADABRA"
table = lzw_table_out(data)

print("| W      |  k  | OUTPUT   | INDEX    | SYMBOL |")

for row in table:
    print(f"| {row[0]:<6} | {row[1]:<3} | {str(row[2]):<8} | {str(row[3]):<7} | {row[4]:<10} |")