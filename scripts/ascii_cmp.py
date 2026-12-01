from PIL import Image

img = Image.open('crop_cmp.png').convert('L')
# Print ascii art representation of the cropped region
img_small = img.resize((80, 40))
for y in range(40):
    line = "".join("#" if img_small.getpixel((x, y)) < 120 else " " for x in range(80))
    if line.strip():
        print(line)
