import io
from PIL import Image, ImageFilter, ImageOps, ImageDraw, ImageChops, ImageFont
def ops():
    im = Image.new("RGB", (256, 192), (10, 20, 30)); ImageDraw.Draw(im).rectangle((10, 10, 100, 100), fill=(200, 100, 50))
    gray = im.convert("L")
    def enc(fmt):
        b = io.BytesIO(); im.save(b, fmt); return b.getvalue()
    blobs = {}
    def dec(fmt):
        if fmt not in blobs: blobs[fmt] = enc(fmt)
        i = Image.open(io.BytesIO(blobs[fmt])); i.load(); return i.size
    def text():
        i = im.copy(); ImageDraw.Draw(i).text((5, 5), "hello", font=ImageFont.load_default(), fill=(255, 255, 255)); return i
    return [lambda: im.resize((100, 90), Image.BICUBIC), lambda: im.resize((300, 250), Image.LANCZOS), lambda: im.filter(ImageFilter.GaussianBlur(2)),
            lambda: im.convert("L"), lambda: im.convert("P"), lambda: im.rotate(15), lambda: im.transpose(Image.Transpose.ROTATE_90),
            lambda: im.crop((5, 5, 50, 50)), lambda: ImageOps.autocontrast(im), lambda: im.getbbox(), lambda: im.histogram(), lambda: im.getcolors(),
            lambda: im.quantize(16), lambda: ImageChops.add(im, im), lambda: im.point(lambda v: v // 2), lambda: im.tobytes(),
            lambda: Image.frombytes("RGB", (256, 192), im.tobytes()), lambda: enc("PNG"), lambda: enc("JPEG"), lambda: enc("GIF"), lambda: enc("BMP"),
            lambda: dec("PNG"), lambda: dec("JPEG"), lambda: dec("GIF"), lambda: dec("BMP"), text, lambda: im.thumbnail((50, 50)) or 1,
            lambda: ImageOps.fit(im, (64, 64)), lambda: im.filter(ImageFilter.FIND_EDGES), lambda: gray.getextrema(), lambda: im.split(),
            lambda: ImageOps.equalize(gray), lambda: Image.blend(im, im, 0.5), lambda: im.effect_spread(3), lambda: im.copy().paste((1, 2, 3), (0, 0, 20, 20))]
