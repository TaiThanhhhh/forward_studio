"""Vẽ hai màn hình của phim phone (khung ngắm máy ảnh, màn hình khoá) từ hai khung hình chụp thử: python scripts/films/phone_screens.py <khung ngắm.jpg> <ảnh đã chụp.jpg>"""
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

OUT, W, H, WHITE, GOLD = "engines/closeup/films/img/", 720, 1551, (255, 255, 255), (255, 214, 10)


def font(size):
    return ImageFont.truetype("assets/fonts/Inter-SemiBold.otf", size)


def bar(d, time):
    d.text((70, 34), time, font=font(38), fill=WHITE)
    x, y = 570, 40
    d.rounded_rectangle((x, y, x + 66, y + 32), 9, outline=WHITE, width=3)
    d.rectangle((x + 69, y + 11, x + 73, y + 21), fill=WHITE)
    d.rounded_rectangle((x + 6, y + 6, x + 38, y + 26), 5, fill=WHITE)              # pin còn hơn nửa: máy KHÔNG hết pin
    for i in range(4):
        d.rounded_rectangle((500 + i * 14, y + 24 - i * 7, 510 + i * 14, y + 32), 3, fill=WHITE)
    d.ellipse((345, 38, 375, 68), fill=(0, 0, 0))


def crop(path, box, up=0.42):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if w * box[1] / box[0] > h:
        ww = int(h * box[0] / box[1])
        im = im.crop(((w - ww) // 2, 0, (w + ww) // 2, h))
    else:
        hh = int(w * box[1] / box[0])
        top = int((h - hh) * up)
        im = im.crop((0, top, w, top + hh))
    return ImageEnhance.Brightness(im.resize(box, Image.LANCZOS)).enhance(1.12)


def finder(view, last):
    im = Image.new("RGB", (W, H))
    im.paste(crop(view, (720, 1010), 0.55), (0, 170))
    d = ImageDraw.Draw(im)
    bar(d, "3:42")
    d.ellipse((60, 110, 96, 146), outline=WHITE, width=3)
    d.line((80, 118, 72, 130, 84, 130, 76, 141), fill=GOLD, width=4)
    for i in (1, 2):
        d.line((W * i / 3, 170, W * i / 3, 1180), fill=(205, 210, 220), width=1)
        d.line((0, 170 + 1010 * i / 3, W, 170 + 1010 * i / 3), fill=(205, 210, 220), width=1)
    d.rectangle((122, 340, 252, 470), outline=GOLD, width=3)
    for i, (t, c) in enumerate(((".5", WHITE), ("1×", GOLD), ("3", WHITE))):
        x = 280 + i * 80
        d.ellipse((x - 28, 1090, x + 28, 1146), fill=(30, 30, 32))
        d.text((x, 1118), t, font=font(24), fill=c, anchor="mm")
    for x, t, c in ((190, "VIDEO", WHITE), (360, "PHOTO", GOLD), (550, "PORTRAIT", WHITE)):
        d.text((x, 1232), t, font=font(28), fill=c, anchor="mm")
    d.ellipse((280, 1290, 440, 1450), outline=WHITE, width=9)
    d.ellipse((296, 1306, 424, 1434), fill=WHITE)
    im.paste(crop(last, (100, 100)), (70, 1320))
    d.ellipse((560, 1318, 664, 1422), fill=(44, 44, 48))
    d.arc((588, 1346, 636, 1394), 20, 320, fill=WHITE, width=5)
    d.rounded_rectangle((240, 1512, 480, 1520), 4, fill=WHITE)
    im.save(OUT + "finder.png")


def lock(view):
    im = crop(view, (W, H))
    d = ImageDraw.Draw(im)
    bar(d, "5:18")
    d.text((W / 2, 128), "Saturday, January 9", font=font(36), fill=WHITE, anchor="mm")
    d.text((W / 2, 240), "5:18", font=font(170), fill=WHITE, anchor="mm")
    for x in (110, W - 110):
        d.ellipse((x - 48, 1360, x + 48, 1456), fill=(38, 40, 46))
    d.polygon([(100, 1385), (120, 1385), (115, 1404), (115, 1432), (105, 1432), (105, 1404)], fill=WHITE)
    d.rounded_rectangle((W - 134, 1396, W - 86, 1428), 7, fill=WHITE)
    d.ellipse((W - 120, 1401, W - 100, 1421), fill=(38, 40, 46))
    d.rounded_rectangle((240, 1512, 480, 1520), 4, fill=WHITE)
    im.save(OUT + "photo.png")


if __name__ == "__main__":
    finder(*sys.argv[1:3])
    lock(sys.argv[2])
