from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "teahouse-art-v1" / "textures"
OUT.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(20261129)


def noise2d(size, cells):
    small = RNG.random((cells, cells)).astype(np.float32)
    return np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((size, size), Image.Resampling.BICUBIC), dtype=np.float32) / 255.0


def save_set(name, base, height, roughness, normal_strength=3.0):
    base = np.clip(base, 0, 255).astype(np.uint8)
    height = np.clip(height, 0, 1).astype(np.float32)
    roughness = np.clip(roughness, 0, 1).astype(np.float32)
    Image.fromarray(base).save(OUT / f"{name}_base.png")
    Image.fromarray((roughness * 255).astype(np.uint8)).save(OUT / f"{name}_rough.png")
    dy, dx = np.gradient(height)
    nx = -dx * normal_strength
    ny = dy * normal_strength
    nz = np.ones_like(nx)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack((nx / length, ny / length, nz / length), axis=-1)
    Image.fromarray(((normal * 0.5 + 0.5) * 255).astype(np.uint8)).save(OUT / f"{name}_normal.png")


def terrazzo(size=2048):
    coarse = noise2d(size, 12)
    fine = RNG.random((size, size)).astype(np.float32)
    base_color = np.array([196, 190, 169], dtype=np.float32)
    base = np.zeros((size, size, 3), dtype=np.float32) + base_color
    base += (coarse[..., None] - 0.5) * 18 + (fine[..., None] - 0.5) * 5
    image = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(image)
    palette = [(93, 108, 94), (130, 126, 105), (158, 116, 85), (78, 92, 82), (231, 222, 194), (166, 163, 143), (111, 126, 111)]
    for _ in range(19000):
        x = float(RNG.random() * size)
        y = float(RNG.random() * size)
        radius = float(RNG.uniform(0.8, 4.5))
        color = palette[int(RNG.integers(0, len(palette)))]
        alpha_scale = float(RNG.uniform(0.72, 1.0))
        color = tuple(int(c * alpha_scale + 205 * (1 - alpha_scale)) for c in color)
        count = int(RNG.integers(3, 7))
        points = []
        for i in range(count):
            angle = math.tau * i / count + float(RNG.uniform(-0.22, 0.22))
            r = radius * float(RNG.uniform(0.55, 1.25))
            points.append((x + math.cos(angle) * r, y + math.sin(angle) * r))
        draw.polygon(points, fill=color)
    arr = np.asarray(image).astype(np.float32)
    height = 0.62 + (fine - 0.5) * 0.025
    rough = 0.46 + (coarse - 0.5) * 0.07
    save_set("terrazzo", arr, height, rough, 1.2)


def ceramic_tiles(size=1024, cells=4):
    yy, xx = np.mgrid[0:size, 0:size]
    cell = size // cells
    local_x = xx % cell
    local_y = yy % cell
    edge = np.minimum(np.minimum(local_x, cell - 1 - local_x), np.minimum(local_y, cell - 1 - local_y))
    grout = edge < 5
    bevel = np.clip(edge / 22.0, 0, 1)
    tile_index = (xx // cell) + (yy // cell) * cells
    variation = (tile_index * 37 % 17) / 17.0
    broad = noise2d(size, 24)
    fine = RNG.random((size, size)).astype(np.float32)
    base_green = np.array([48, 88, 70], dtype=np.float32)
    arr = np.zeros((size, size, 3), dtype=np.float32) + base_green
    arr += (variation[..., None] - 0.5) * np.array([11, 17, 13])
    arr += (broad[..., None] - 0.5) * 10 + (fine[..., None] - 0.5) * 3
    arr += ((1 - bevel)[..., None]) * np.array([17, 19, 14])
    grout_color = np.array([151, 151, 127], dtype=np.float32)
    arr[grout] = grout_color + (fine[grout, None] - 0.5) * 8
    height = 0.36 + bevel * 0.42 + (fine - 0.5) * 0.008
    height[grout] = 0.27
    rough = 0.27 + (broad - 0.5) * 0.08
    rough[grout] = 0.78
    save_set("jade_tile", arr, height, rough, 4.5)


def plaster(size=1024):
    large = noise2d(size, 8)
    middle = noise2d(size, 42)
    fine = RNG.random((size, size)).astype(np.float32)
    base = np.zeros((size, size, 3), dtype=np.float32) + np.array([211, 198, 169])
    base += (large[..., None] - 0.5) * 17 + (middle[..., None] - 0.5) * 9 + (fine[..., None] - 0.5) * 3
    height = 0.55 + (middle - 0.5) * 0.05 + (fine - 0.5) * 0.018
    rough = 0.82 + (middle - 0.5) * 0.08
    save_set("lime_plaster", base, height, rough, 2.2)


def wood(size=1024):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    broad = noise2d(size, 18)
    warp = np.sin(yy / 51.0) * 9 + np.sin(yy / 139.0) * 15
    grain = np.sin((xx + warp) * 0.055 + np.sin(yy * 0.012) * 3.0)
    fine_grain = np.sin((xx + warp * 0.35) * 0.29) * 0.35
    value = grain * 0.5 + fine_grain + (broad - 0.5) * 1.2
    base = np.zeros((size, size, 3), dtype=np.float32) + np.array([91, 57, 34])
    base += value[..., None] * np.array([15, 10, 6])
    for _ in range(7):
        cx = float(RNG.uniform(0, size))
        cy = float(RNG.uniform(0, size))
        ring = np.sqrt(((xx - cx) / 2.8) ** 2 + (yy - cy) ** 2)
        knot = np.sin(ring * 0.12) * np.exp(-ring / 180.0)
        base += knot[..., None] * np.array([8, 5, 2])
    height = 0.58 + value * 0.018
    rough = 0.39 + (broad - 0.5) * 0.09
    save_set("aged_wood", base, height, rough, 2.0)


def wall_art():
    w, h = 900, 1200
    paper = Image.new("RGB", (w, h), (225, 215, 187))
    draw = ImageDraw.Draw(paper)
    for i in range(9):
        y = 520 + i * 42
        color = (112 + i * 8, 126 + i * 7, 113 + i * 7)
        points = [(0, h), (0, y + 90)]
        for x in range(0, w + 90, 90):
            peak = y - math.sin(x * 0.012 + i) * (120 - i * 7) - (x % 270) * 0.18
            points.append((x, peak))
        points.extend([(w, h), (0, h)])
        draw.polygon(points, fill=color)
    draw.ellipse((650, 160, 735, 245), fill=(177, 93, 65))
    font_path = "C:/Windows/Fonts/simkai.ttf"
    try:
        font = ImageFont.truetype(font_path, 92)
        small = ImageFont.truetype(font_path, 34)
    except OSError:
        font = ImageFont.truetype("C:/Windows/Fonts/simsun.ttc", 92)
        small = ImageFont.truetype("C:/Windows/Fonts/simsun.ttc", 34)
    draw.text((105, 110), "一", font=font, fill=(49, 55, 45))
    draw.text((105, 220), "盅", font=font, fill=(49, 55, 45))
    draw.text((105, 350), "两", font=font, fill=(49, 55, 45))
    draw.text((105, 460), "件", font=font, fill=(49, 55, 45))
    draw.text((110, 600), "茶中有日月", font=small, fill=(72, 77, 62))
    draw.rectangle((116, 675, 176, 735), outline=(151, 60, 43), width=5)
    draw.text((126, 684), "茶", font=small, fill=(151, 60, 43))
    paper.save(OUT / "wall_art.png")


if __name__ == "__main__":
    terrazzo()
    ceramic_tiles()
    plaster()
    wood()
    wall_art()
    print(f"Generated texture sets in {OUT}")
