#!/usr/bin/env python3
"""Render the profile banner with ``python3 scripts/render_banner.py``.

Install Pillow first with ``python3 -m pip install Pillow``.
"""

from math import cos, radians, sin, tau
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


WIDTH, HEIGHT = 1600, 533
SIZE = (WIDTH, HEIGHT)
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "profile-orbit-code.jpg"
ORIGIN = (1117, 256)
CYAN = (81, 248, 233)
VIOLET = (173, 120, 255)
PINK = (249, 99, 206)


def add_light(image, center, radius, color, intensity):
    mask = ImageOps.invert(Image.radial_gradient("L"))
    mask = mask.point([round(intensity * (value / 255) ** 3) for value in range(256)])
    width, height = radius[0] * 2, radius[1] * 2
    box = (center[0] - radius[0], center[1] - radius[1])
    image.paste(Image.new("RGB", (width, height), color), box, mask.resize((width, height)))


def draw_background():
    image = Image.new("RGB", SIZE, (6, 10, 24))
    add_light(image, (1070, 220), (790, 470), (41, 52, 147), 195)
    add_light(image, (1510, 525), (660, 450), (113, 23, 128), 170)
    add_light(image, (180, 425), (720, 360), (13, 71, 100), 145)

    draw = ImageDraw.Draw(image, "RGBA")
    for x in range(64, WIDTH, 48):
        draw.line((x, 0, x, HEIGHT), fill=(138, 158, 229, 15))
    for y in range(32, HEIGHT, 48):
        draw.line((0, y, WIDTH, y), fill=(138, 158, 229, 15))

    random = Random(1202)
    for _ in range(185):
        x, y = random.randrange(65, WIDTH - 40), random.randrange(28, HEIGHT - 25)
        alpha = random.randrange(15, 80)
        draw.point((x, y), fill=(169, 213, 255, alpha))

    draw.rounded_rectangle((25, 25, WIDTH - 26, HEIGHT - 26), 22, outline=(120, 150, 219, 83))
    draw.line(((50, 83), (50, 53), (83, 53)), fill=(*CYAN, 180), width=2)
    lower_corner = ((WIDTH - 83, HEIGHT - 53), (WIDTH - 51, HEIGHT - 53), (WIDTH - 51, HEIGHT - 83))
    draw.line(lower_corner, fill=(*PINK, 180), width=2)
    return image


def ellipse_point(angle, axes, tilt):
    x, y = axes[0] * cos(angle), axes[1] * sin(angle)
    return ORIGIN[0] + x * cos(tilt) - y * sin(tilt), ORIGIN[1] + x * sin(tilt) + y * cos(tilt)


def draw_orbits(image):
    lines = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(lines)
    rings = (
        ((374, 107), -19, CYAN, 0.04),
        ((342, 125), 22, VIOLET, 0.47),
        ((264, 97), -36, PINK, 0.73),
    )
    satellites = []
    for axes, tilt_degrees, color, phase in rings:
        tilt = radians(tilt_degrees)
        for step in range(240):
            start = step / 240 * tau
            end = (step + 1) / 240 * tau
            alpha = round(55 + 185 * (0.5 + 0.5 * cos(start - phase * tau)) ** 3)
            segment = (ellipse_point(start, axes, tilt), ellipse_point(end, axes, tilt))
            draw.line(segment, fill=(*color, alpha), width=3)
        satellites.append((ellipse_point(phase * tau, axes, tilt), color))

    sphere = Image.new("RGBA", SIZE)
    sphere_draw = ImageDraw.Draw(sphere)
    x, y = ORIGIN
    radius = 121

    def project(longitude, latitude):
        horizontal = radius * cos(latitude) * cos(longitude)
        depth = radius * cos(latitude) * sin(longitude)
        vertical = radius * sin(latitude)
        pitch = radians(-24)
        return x + horizontal, y + vertical * cos(pitch) - depth * sin(pitch)

    bounds = (x - radius, y - radius, x + radius, y + radius)
    sphere_draw.ellipse(bounds, fill=(12, 18, 49, 230), outline=(*CYAN, 195), width=2)
    for latitude in range(-60, 61, 15):
        points = [project(step / 150 * tau, radians(latitude)) for step in range(151)]
        sphere_draw.line(points, fill=(*CYAN, 91), width=2)
    for longitude in range(0, 360, 30):
        points = [project(radians(longitude), radians(step)) for step in range(-90, 91)]
        sphere_draw.line(points, fill=(*VIOLET, 81), width=2)
    diamond = [(x, y - 48), (x + 34, y), (x, y + 48), (x - 34, y)]
    sphere_draw.polygon(diamond, fill=(31, 53, 108, 255), outline=(*CYAN, 255), width=2)
    sphere_draw.line((diamond[0], (x, y + 11), diamond[1]), fill=(225, 253, 255, 235), width=2)
    sphere_draw.line((diamond[3], (x, y + 11), diamond[2]), fill=(*VIOLET, 255), width=2)

    for (px, py), color in satellites:
        draw.ellipse((px - 7, py - 7, px + 7, py + 7), fill=(*color, 255))
        draw.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(228, 253, 255, 255))

    image = Image.alpha_composite(image.convert("RGBA"), lines.filter(ImageFilter.GaussianBlur(7)))
    image = Image.alpha_composite(image, lines)
    image = Image.alpha_composite(image, sphere.filter(ImageFilter.GaussianBlur(13)))
    return Image.alpha_composite(image, sphere).convert("RGB")


def load_font(size, names):
    for name in names:
        try:
            return ImageFont.truetype(name, size=size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def draw_identity(image):
    draw = ImageDraw.Draw(image)
    headline = load_font(170, ("Arial Black.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"))
    handle = load_font(47, ("Menlo.ttc", "DejaVuSansMono.ttf", "Courier New.ttf"))
    draw.text((116, 152), "JOE", font=headline, fill=(247, 251, 255), stroke_width=1, anchor="lt")
    draw.text((124, 317), "@qiaoyupi", font=handle, fill=CYAN, anchor="lt")
    draw.rounded_rectangle((124, 405, 204, 409), 2, fill=CYAN)
    draw.rounded_rectangle((213, 405, 248, 409), 2, fill=VIOLET)
    draw.rounded_rectangle((257, 405, 269, 409), 2, fill=PINK)


if __name__ == "__main__":
    banner = draw_orbits(draw_background())
    draw_identity(banner)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    banner.save(OUTPUT, quality=90, optimize=True, progressive=True)
