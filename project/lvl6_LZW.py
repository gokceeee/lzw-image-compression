import os
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import numpy as np

from lvl1_LZW import (
    run_level1_compress as lvl1_compress_file,
    run_level1_decompress as lvl1_decompress_file
)

# Selected paths
image_path = None
text_path = None
last_dir = os.getcwd()
preview_mode = "color"

# Preview size for GUI panels
IMG_W, IMG_H = 300, 220


def fit_image(path):
    img = Image.open(path)
    img.thumbnail((IMG_W, IMG_H))
    return ImageTk.PhotoImage(img)


def show_image(panel, path):
    img = fit_image(path)
    panel.config(image=img, text="")
    panel.image = img


def fit_pil_image(img):
    img = img.copy()
    img.thumbnail((IMG_W, IMG_H))
    return ImageTk.PhotoImage(img)


def make_preview_image(path, mode="color"):
    img = Image.open(path).convert("RGB")
    arr = np.array(img)

    if mode == "gray":
        g = np.array(Image.open(path).convert("L"))
        img = Image.fromarray(g)
    elif mode == "red":
        red = np.zeros_like(arr)
        red[:, :, 0] = arr[:, :, 0]
        img = Image.fromarray(red)
    elif mode == "green":
        green = np.zeros_like(arr)
        green[:, :, 1] = arr[:, :, 1]
        img = Image.fromarray(green)
    elif mode == "blue":
        blue = np.zeros_like(arr)
        blue[:, :, 2] = arr[:, :, 2]
        img = Image.fromarray(blue)
    else:
        img = Image.fromarray(arr)

    return fit_pil_image(img)


def show_original_preview(mode="color"):
    global preview_mode
    preview_mode = mode

    if not image_path or not os.path.exists(image_path):
        return

    img = make_preview_image(image_path, mode)
    original_panel.config(image=img, text="")
    original_panel.image = img


def set_status(txt):
    status_label.config(text="Status: " + txt)


def clear_info():
    for lbl in metric_values.values():
        lbl.config(text="-")


def update_info(info):
    keys = {
        "Entropy": "entropy",
        "Average Code Length": "avg_code",
        "Compression Ratio": "ratio",
        "Compression Gain (%)": "gain",
        "Input Size": "input_size",
        "Compressed Size": "compressed_size",
        "Same Image": "same_image"
    }

    for label, key in keys.items():
        metric_values[label].config(text=str(info.get(key, "-")))


def open_file():
    global image_path, text_path, last_dir

    path = filedialog.askopenfilename(
        initialdir=last_dir,
        filetypes=[
            ("All Supported", "*.bmp *.png *.jpg *.jpeg *.txt *.bin"),
            ("Image files", "*.bmp *.png *.jpg *.jpeg"),
            ("Text/Bin files", "*.txt *.bin")
        ]
    )

    if not path:
        return

    last_dir = os.path.dirname(path)
    ext = os.path.splitext(path)[1].lower()

    file_name.config(text=os.path.basename(path))
    clear_info()

    if ext in [".bmp", ".png", ".jpg", ".jpeg"]:
        image_path = path
        text_path = None
        show_original_preview("color")
        restored_panel.config(image="", text="No image")
        restored_panel.image = None
        set_status("Image loaded")

    elif ext in [".txt", ".bin"]:
        text_path = path
        image_path = None
        original_panel.config(image="", text=os.path.basename(path))
        original_panel.image = None
        restored_panel.config(image="", text="No output")
        restored_panel.image = None
        set_status("Text/Bin file loaded")


def entropy_image(path):
    arr = np.array(Image.open(path)).ravel()
    if arr.size == 0:
        return 0

    vals, counts = np.unique(arr, return_counts=True)
    probs = counts / counts.sum()
    return round(float(-np.sum(probs * np.log2(probs))), 4)


def same_image(path1, path2):
    try:
        img1 = np.array(Image.open(path1))
        img2 = np.array(Image.open(path2))
        return np.array_equal(img1, img2)
    except:
        return False


def make_info(input_path, compressed_path, restored_path):
    input_size = os.path.getsize(input_path) if os.path.exists(input_path) else 0
    compressed_size = os.path.getsize(compressed_path) if os.path.exists(compressed_path) else 0

    try:
        arr = np.array(Image.open(input_path))
        avg_code = round((compressed_size * 8) / arr.size, 4) if arr.size > 0 and compressed_size > 0 else "-"
    except:
        avg_code = "-"

    gain = round((1 - compressed_size / input_size) * 100, 2) if input_size > 0 and compressed_size > 0 else "-"

    return {
        "entropy": entropy_image(input_path) if os.path.exists(input_path) else "-",
        "avg_code": avg_code,
        "ratio": round(compressed_size / input_size, 4) if input_size > 0 and compressed_size > 0 else "-",
        "gain": gain,
        "input_size": input_size,
        "compressed_size": compressed_size,
        "same_image": same_image(input_path, restored_path)
    }


def run_level1_compress_gui():
    global text_path

    if not text_path or not text_path.lower().endswith(".txt"):
        messagebox.showwarning("Warning", "Open .txt file first.")
        return

    try:
        set_status("Running Level 1 Compress...")
        gui.update()

        comp_path, info = lvl1_compress_file(text_path)

        restored_panel.config(image="", text=os.path.basename(comp_path))
        restored_panel.image = None

        update_info(info)
        set_status("Level 1 Compress finished")

    except Exception as e:
        messagebox.showerror("Error", str(e))
        set_status("Level 1 Compress failed")


def run_level1_decompress_gui():
    global text_path

    if not text_path or not text_path.lower().endswith(".bin"):
        messagebox.showwarning("Warning", "Open .bin file first.")
        return

    try:
        set_status("Running Level 1 Decompress...")
        gui.update()

        out_path, info = lvl1_decompress_file(text_path)

        restored_panel.config(image="", text=os.path.basename(out_path))
        restored_panel.image = None

        update_info(info)
        set_status("Level 1 Decompress finished")

    except Exception as e:
        messagebox.showerror("Error", str(e))
        set_status("Level 1 Decompress failed")


def run_image_compress(func, name):
    if not image_path:
        messagebox.showwarning("Warning", "Open image first.")
        return

    try:
        set_status("Running " + name + "...")
        gui.update()

        result = func(image_path)

        if isinstance(result, tuple) and len(result) == 2:
            comp_path, info = result
        else:
            comp_path, info = result, {}

        restored_panel.config(image="", text=os.path.basename(comp_path))
        restored_panel.image = None

        if not info:
            input_size = os.path.getsize(image_path) if os.path.exists(image_path) else 0
            compressed_size = os.path.getsize(comp_path) if os.path.exists(comp_path) else 0

            try:
                arr = np.array(Image.open(image_path))
                avg_code = round((compressed_size * 8) / arr.size, 4) if arr.size > 0 and compressed_size > 0 else "-"
            except:
                avg_code = "-"

            gain = round((1 - compressed_size / input_size) * 100, 2) if input_size > 0 and compressed_size > 0 else "-"

            info = {
                "entropy": entropy_image(image_path) if os.path.exists(image_path) else "-",
                "avg_code": avg_code,
                "ratio": round(compressed_size / input_size, 4) if input_size > 0 and compressed_size > 0 else "-",
                "gain": gain,
                "input_size": input_size,
                "compressed_size": compressed_size,
                "same_image": "-"
            }

        update_info(info)
        set_status(name + " finished")

    except Exception as e:
        messagebox.showerror("Error", str(e))
        set_status(name + " failed")


def run_image_decompress(func, name):
    if not text_path:
        messagebox.showwarning("Warning", "Open .bin file first.")
        return

    try:
        set_status("Running " + name + "...")
        gui.update()

        result = func(text_path)

        if isinstance(result, tuple) and len(result) == 2:
            out_path, info = result
        else:
            out_path, info = result, {}

        if os.path.exists(out_path):
            show_image(restored_panel, out_path)
        else:
            restored_panel.config(image="", text="Output not found")
            restored_panel.image = None

        update_info(info)
        set_status(name + " finished")

    except Exception as e:
        messagebox.showerror("Error", str(e))
        set_status(name + " failed")


def run_level2_compress(path):
    from lvl2_LZW import run_level2_compress
    return run_level2_compress(path)


def run_level2_decompress(path):
    from lvl2_LZW import run_level2_decompress
    return run_level2_decompress(path)


def run_level3_compress_gui():
    if not image_path:
        messagebox.showwarning("Warning", "Open image first.")
        return

    try:
        set_status("Running Level 3 Compress...")
        gui.update()

        from lvl3_LZW import run_level3_compress
        result = run_level3_compress(image_path)

        if isinstance(result, tuple) and len(result) == 2:
            comp_path, info = result
        else:
            comp_path, info = result, {}

        restored_panel.config(image="", text=os.path.basename(comp_path))
        restored_panel.image = None
        update_info(info)
        set_status("Level 3 Compress finished")

    except Exception as e:
        messagebox.showerror("Error", str(e))
        set_status("Level 3 Compress failed")


def run_level3_decompress_gui():
    if not text_path:
        messagebox.showwarning("Warning", "Open .bin file first.")
        return

    try:
        set_status("Running Level 3 Decompress...")
        gui.update()

        from lvl3_LZW import run_level3_decompress
        result = run_level3_decompress(text_path)

        if isinstance(result, tuple) and len(result) == 2:
            out_path, info = result
        else:
            out_path, info = result, {}

        if os.path.exists(out_path):
            show_image(restored_panel, out_path)
        else:
            restored_panel.config(image="", text="Output not found")
            restored_panel.image = None

        update_info(info)
        set_status("Level 3 Decompress finished")

    except Exception as e:
        messagebox.showerror("Error", str(e))
        set_status("Level 3 Decompress failed")


def run_level4_compress(path):
    from lvl4_LZW import run_level4_compress
    return run_level4_compress(path)


def run_level4_decompress(path):
    from lvl4_LZW import run_level4_decompress
    return run_level4_decompress(path)


def run_level5_compress(path):
    from lvl5_LZW import run_level5_compress
    return run_level5_compress(path)


def run_level5_decompress(path):
    from lvl5_LZW import run_level5_decompress
    return run_level5_decompress(path)


# ---------------- GUI ---------------- #

gui = tk.Tk()
gui.title("Level 6 - LZW GUI")
gui.geometry("1040x860")
gui.configure(bg="#eeeeee")
gui.resizable(True, True)

title_label = tk.Label(
    gui,
    text="LZW Compression / Decompression GUI",
    font=("Arial", 15, "bold"),
    bg="#eeeeee"
)
title_label.pack(pady=(8, 4))

top = tk.Frame(gui, bg="#eeeeee")
top.pack(pady=6)

for i, title in enumerate(["Original", "Restored"]):
    frame = tk.LabelFrame(top, text=title, bg="white", width=340, height=240)
    frame.grid(row=0, column=i, padx=16)
    frame.pack_propagate(False)

    panel = tk.Label(frame, text="No image", bg="white")
    panel.pack(expand=True)

    if i == 0:
        original_panel = panel

        btns = tk.Frame(top, bg="#eeeeee")
        btns.grid(row=1, column=0, pady=5)

        for j, m in enumerate(["color", "gray", "red", "green", "blue"]):
            tk.Button(
                btns,
                text=m.capitalize(),
                command=lambda x=m: show_original_preview(x),
                width=6
            ).grid(row=0, column=j, padx=2)

    else:
        restored_panel = panel

file_frame = tk.LabelFrame(gui, text="File Selection", bg="#eeeeee", font=("Arial", 10, "bold"), padx=8, pady=8)
file_frame.pack(padx=20, pady=6, fill="x")

tk.Button(file_frame, text="Open File", width=14, command=open_file).grid(row=0, column=0, padx=4, pady=3)
file_name = tk.Label(file_frame, text="None", bg="#eeeeee", anchor="w")
file_name.grid(row=0, column=3, padx=4, pady=3, sticky="w")

ops_frame = tk.LabelFrame(gui, text="Operations", bg="#eeeeee", font=("Arial", 10, "bold"), padx=4, pady=4)
ops_frame.pack(padx=20, pady=4, fill="x")

# Level 1
l1_frame = tk.LabelFrame(ops_frame, text="Level 1", bg="#eeeeee", padx=6, pady=6)
l1_frame.grid(row=0, column=0, padx=6, pady=4, sticky="n")

tk.Button(
    l1_frame,
    text="Compress",
    width=12,
    command=run_level1_compress_gui
).grid(row=0, column=0, padx=3, pady=3)

tk.Button(
    l1_frame,
    text="Decompress",
    width=12,
    command=run_level1_decompress_gui
).grid(row=0, column=1, padx=3, pady=3)

# Level 2
l2_frame = tk.LabelFrame(ops_frame, text="Level 2", bg="#eeeeee", padx=6, pady=6)
l2_frame.grid(row=0, column=1, padx=6, pady=4, sticky="n")

tk.Button(
    l2_frame,
    text="Compress",
    width=12,
    height=1,
    command=lambda: run_image_compress(run_level2_compress, "Level 2 Compress")
).grid(row=0, column=0, padx=3, pady=3)

tk.Button(
    l2_frame,
    text="Decompress",
    width=12,
    height=1,
    command=lambda: run_image_decompress(run_level2_decompress, "Level 2 Decompress")
).grid(row=0, column=1, padx=3, pady=3)

# Level 3
l3_frame = tk.LabelFrame(ops_frame, text="Level 3", bg="#eeeeee", padx=6, pady=6)
l3_frame.grid(row=0, column=2, padx=6, pady=4, sticky="n")

tk.Button(l3_frame, text="Compress", width=12, height=1, command=run_level3_compress_gui).grid(row=0, column=0, padx=3, pady=3)
tk.Button(l3_frame, text="Decompress", width=12, height=1, command=run_level3_decompress_gui).grid(row=0, column=1, padx=3, pady=3)

# Level 4
l4_frame = tk.LabelFrame(ops_frame, text="Level 4", bg="#eeeeee", padx=6, pady=6)
l4_frame.grid(row=1, column=0, padx=6, pady=4, sticky="n")

tk.Button(
    l4_frame,
    text="Compress",
    width=12,
    height=1,
    command=lambda: run_image_compress(run_level4_compress, "Level 4 Compress")
).grid(row=0, column=0, padx=3, pady=3)

tk.Button(
    l4_frame,
    text="Decompress",
    width=12,
    height=1,
    command=lambda: run_image_decompress(run_level4_decompress, "Level 4 Decompress")
).grid(row=0, column=1, padx=3, pady=3)

# Level 5
l5_frame = tk.LabelFrame(ops_frame, text="Level 5", bg="#eeeeee", padx=6, pady=6)
l5_frame.grid(row=1, column=1, padx=6, pady=4, sticky="n")

tk.Button(
    l5_frame,
    text="Compress",
    width=12,
    height=1,
    command=lambda: run_image_compress(run_level5_compress, "Level 5 Compress")
).grid(row=0, column=0, padx=3, pady=3)

tk.Button(
    l5_frame,
    text="Decompress",
    width=12,
    height=1,
    command=lambda: run_image_decompress(run_level5_decompress, "Level 5 Decompress")
).grid(row=0, column=1, padx=3, pady=3)

info_frame = tk.LabelFrame(gui, text="Information", bg="white", font=("Arial", 10, "bold"), bd=1, relief="solid")
info_frame.pack(padx=20, pady=(8, 18), fill="x")

metrics = [
    "Entropy",
    "Average Code Length",
    "Compression Ratio",
    "Compression Gain (%)",
    "Input Size",
    "Compressed Size",
    "Same Image"
]

metric_values = {}
for i, metric in enumerate(metrics):
    tk.Label(
        info_frame,
        text=metric + ":",
        bg="white",
        width=22,
        anchor="w",
        font=("Arial", 10, "bold")
    ).grid(row=i, column=0, padx=10, pady=1, sticky="w")

    value = tk.Label(info_frame, text="-", bg="white", anchor="w")
    value.grid(row=i, column=1, padx=10, pady=1, sticky="w")
    metric_values[metric] = value

status_label = tk.Label(gui, text="Status: Ready", bd=1, relief="sunken", anchor="w")
status_label.pack(side="bottom", fill="x", pady=(4, 0))
gui.mainloop()