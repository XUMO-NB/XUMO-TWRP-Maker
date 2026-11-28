from PIL import Image, ImageDraw
import os

S = 256
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
# 圆角底
d.rounded_rectangle([8, 8, S-8, S-8], radius=54, fill=(22, 22, 26, 255))
# 圆角蓝环
d.rounded_rectangle([8, 8, S-8, S-8], radius=54, outline=(0, 144, 202, 255), width=6)
# 中心齿轮状"扳手/刷子"抽象：取 TWRP 风格的三段弧
cx = cy = S // 2
# 外弧
d.arc([cx-72, cy-72, cx+72, cy+72], start=210, end=330, fill=(0, 144, 202, 255), width=18)
d.arc([cx-72, cy-72, cx+72, cy+72], start=30, end=150, fill=(118, 255, 3, 255), width=18)
# 中心三角（play/刷入 意象）
d.polygon([(cx-26, cy-34), (cx-26, cy+34), (cx+36, cy)], fill=(232, 232, 236, 255))
os.makedirs("build", exist_ok=True)
img.save("build/icon.png")
img.save("build/icon.ico", sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
print("icon ok")
