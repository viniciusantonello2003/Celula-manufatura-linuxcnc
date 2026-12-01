from PIL import Image

img_path = r'C:\Users\compu\.gemini\antigravity\brain\e1c79d8b-b160-4dea-8f28-51cbb7625275\.user_uploaded\media_1795550629559_33dfef13.jpg'
img = Image.open(img_path)
w, h = img.size

# The comparison block is roughly in the middle horizontal, around 45% to 55% width, and 45% to 60% height
crop_box = (int(w * 0.30), int(h * 0.40), int(w * 0.55), int(h * 0.65))
cropped = img.crop(crop_box)
cropped.save('crop_cmp.png')
print("Cropped successfully, size:", cropped.size)
