"""Cartesian coordinates with the origin at the image center. Points are column vectors."""

from io import BytesIO
import math
import numpy as np
from PIL import Image, ImageDraw, ImageOps

TRANSFORMS = ("Rotation", "Scaling", "Reflection", "Shearing", "Translation")
AXES = ("x-axis", "y-axis", "Line y = x", "Line y = −x", "Origin")


def matrix(i, p, q=0):
    M = np.eye(3)
    if i == 0:
        a = math.radians(p)
        c, s = math.cos(a), math.sin(a)
        M[:2, :2] = [[c, -s], [s, c]]
    elif i == 1:
        M[0, 0], M[1, 1] = p, q
    elif i == 2:
        M[:2, :2] = (
            [[1, 0], [0, -1]],
            [[-1, 0], [0, 1]],
            [[0, 1], [1, 0]],
            [[0, -1], [-1, 0]],
            [[-1, 0], [0, -1]],
        )[p]
    elif i == 3:
        M[:2, :2] = [[1, p], [q, 1]]
    elif i == 4:
        M[0, 2], M[1, 2] = p, q
    else:
        raise ValueError("Unknown transformation")
    M[np.abs(M) < 1e-12] = 0
    return M


def sample():
    # An asymmetric sample makes changes in orientation easy to see.
    img = Image.new("RGB", (960, 720), "#fff1d5")
    d = ImageDraw.Draw(img)
    ink, blue, red, gold, green, cream = (
        "#15283d",
        "#504ae2",
        "#f76644",
        "#ffbf35",
        "#00897c",
        "#fff1d5",
    )
    d.rectangle((0, 0, 319, 359), blue)
    d.ellipse((38, 58, 282, 302), gold)
    d.pieslice((370, 40, 650, 320), 90, 270, fill=red)
    d.rectangle((510, 40, 639, 319), red)
    d.rectangle((640, 0, 959, 359), ink)
    for x in range(640, 960, 64):
        d.polygon([(x, 359), (x + 64, 359), (x + 64, 0)], fill=green)
    d.rectangle((0, 360, 319, 719), gold)
    for r in range(316, 0, -50):
        d.pieslice(
            (-r, 720 - r, r, 720 + r),
            270,
            360,
            fill=ink if (316 - r) // 50 % 2 == 0 else gold,
        )
    d.rectangle((320, 360, 639, 719), green)
    d.polygon([(320, 720), (640, 360), (640, 720)], fill=blue)
    d.polygon(
        [
            (380, 550),
            (480, 437),
            (580, 550),
            (521, 550),
            (521, 647),
            (439, 647),
            (439, 550),
        ],
        fill=cream,
    )
    d.rectangle((640, 360, 959, 719), red)
    for x in [720, 880]:
        for y in [450, 630]:
            d.ellipse((x - 60, y - 60, x + 60, y + 60), fill=cream)
    return img.convert("RGBA")


def read_photo(data):
    with Image.open(BytesIO(data), formats=["PNG", "JPEG", "WEBP"]) as im:
        if im.width * im.height > 20_000_000:
            raise ValueError("The maximum image size is 20 megapixels.")
        out = ImageOps.exif_transpose(im).convert("RGBA")
        original = out.size
        out.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        return out, original


def image_frame(size):
    """Columns A, B, C, D are the outer corners, clockwise from top left."""
    w, h = size
    x, y = w / 2, h / 2
    return np.array([[-x, x, x, -x], [y, y, -y, -y], [1.0, 1.0, 1.0, 1.0]])


def compare(im, M):
    # Use the same canvas bounds for both panels, including any translation.
    w, h = im.size
    base = np.array([[1, 0, -w / 2], [0, -1, h / 2], [0, 0, 1.0]])
    corners = image_frame(im.size)
    both = np.hstack((corners, M @ corners))
    left, bottom = both[:2].min(axis=1)
    right, top = both[:2].max(axis=1)
    scale = min(1.0, 2400 / max(right - left, top - bottom))
    canvas = tuple(
        max(1, math.ceil(round(v * scale, 9))) for v in (right - left, top - bottom)
    )
    screen = np.array(
        [[scale, 0, -left * scale], [0, -scale, top * scale], [0, 0, 1.0]]
    )

    def render(m):
        inverse = np.linalg.inv(screen @ m @ base)
        return im.transform(
            canvas,
            Image.Transform.AFFINE,
            tuple(inverse[:2].flatten()),
            resample=Image.Resampling.BICUBIC,
        )

    return render(np.eye(3)), render(M)


def png(im):
    data = BytesIO()
    im.save(data, "PNG")
    return data.getvalue()
