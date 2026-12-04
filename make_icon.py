"""icon.ico uretir (Pillow gerekir). Sadece bir kez calistir."""
from PIL import Image, ImageDraw

S = 256
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((8, 8, S - 8, S - 8), radius=56, fill=(20, 20, 24, 255),
                    outline=(139, 92, 246, 255), width=8)
d.rectangle((108, 52, 148, 136), fill=(167, 139, 250, 255))
d.polygon([(66, 128), (190, 128), (128, 196)], fill=(167, 139, 250, 255))
d.rounded_rectangle((64, 206, 192, 222), radius=8, fill=(139, 92, 246, 255))
img.save("icon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("icon.ico yazildi")
