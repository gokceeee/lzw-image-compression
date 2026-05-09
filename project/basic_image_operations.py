from PIL import Image
import numpy as np

# Function that reads a PIL image from a file
def read_image_from_file(img_file_path):
    img = Image.open(img_file_path)
    return img

# Function that writes a PIL image to a file
def write_image_to_file(img, img_file_path):
    img.save(img_file_path, 'bmp')

# Convert RGB image to grayscale
def color_to_gray(img):
    img_gray = img.convert('L')
    return img_gray

# Convert PIL image to numpy array
def PIL_to_np(img):
   img_array = np.array(img)
   return img_array

# Convert numpy array to PIL image
def np_to_PIL(img_array):
   img = Image.fromarray(np.uint8(img_array))
   return img