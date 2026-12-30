"""Remove baked-in white / gray / checkerboard backgrounds from the asset JPGs
and export transparent WebP cut-outs into assets/img/."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets" / "raw"
OUT = ROOT / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)

# name -> (output name, sat threshold, brightness threshold, checker?)
CFG = {
    "img1.jpg":  ("seal",       14, 205, False),
    "img2.jpg":  ("peony",      14, 232, False),
    "img3.jpg":  ("lily",       10, 198, True),
    "img4.jpg":  ("arch",       10, 238, False),
    "img5.jpg":  ("sakura",     14, 215, True),
    "img6.jpg":  ("gunungan",   18, 225, False),
    "img7.jpg":  ("pedestal",   10, 222, True),
    "img8.jpg":  ("pampas",      9, 222, True),
    "img9.jpg":  ("pinkbush",   16, 210, True),
    "img10.jpg": ("fountain",    8, 246, False),
    "img11.jpg": ("bouquet",    12, 238, False),
    "img12.jpg": ("butterfly",  12, 238, False),
}


def process(src: Path, name, sat_t, bright_t, checker):
    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    mx, mn = a.max(2), a.min(2)
    sat = mx - mn
    bglike = (sat <= sat_t) & (mn >= bright_t)
    if name == "pedestal":
        # precise checkerboard model: squares ~27.5px, first boundary at 26.5, top-left gray(238)
        H, W = mx.shape
        sq, off = 27.52, 26.5
        ys, xs = np.mgrid[0:H, 0:W]
        fx = (xs - off) / sq + 1
        fy = (ys - off) / sq + 1
        ix, iy = np.floor(fx).astype(int), np.floor(fy).astype(int)
        exp = np.where((ix + iy) % 2 == 0, 238, 255)
        lum = a.mean(2)
        near = (np.abs(fx - np.round(fx)) * sq < 1.6) | (np.abs(fy - np.round(fy)) * sq < 1.6)
        bglike = (sat <= 8) & ((np.abs(lum - exp) <= 4) | (near & (lum >= 234)))

    lab, n = ndi.label(bglike)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    border.discard(0)
    bg = np.isin(lab, list(border))

    # enclosed background holes (e.g. between branches)
    sizes = ndi.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    lum = a.mean(2)
    slices = ndi.find_objects(lab)
    for i, s in enumerate(sizes, start=1):
        if i in border or s < 250:
            continue
        sl = slices[i - 1]
        sub = lab[sl] == i
        reg = np.zeros_like(bg)
        reg[sl] = sub
        vals = lum[sl][sub]
        if checker:
            # checkerboard holes contain both light & darker squares
            if (vals > 248).mean() > 0.2 and (vals < 240).mean() > 0.2:
                bg |= reg
        else:
            if (vals > 249).mean() > 0.9 and s > 600:
                bg |= reg

    fg = ~bg
    # clean speckles
    fg = ndi.binary_opening(fg, iterations=1)
    fg = ndi.binary_fill_holes(fg) if name in ("seal", "peony", "butterfly") else fg
    lab2, n2 = ndi.label(fg)
    if n2:
        sz = ndi.sum(fg, lab2, index=np.arange(1, n2 + 1))
        keep = np.zeros(n2 + 1, bool)
        keep[1:] = sz >= max(60, sz.max() * 0.002)
        fg = keep[lab2]
    fg = ndi.binary_erosion(fg, iterations=1)

    alpha = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9))
    rgba = im.copy()
    rgba.putalpha(alpha)

    bbox = alpha.getbbox()
    if bbox:
        pad = 4
        bbox = (max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad))
        rgba = rgba.crop(bbox)
    rgba.save(OUT / f"{name}.webp", "WEBP", quality=88, method=6)
    rgba.save(OUT / f"{name}.png", optimize=True)
    return rgba


def sheet(imgs):
    W = 260
    tiles = []
    for nm, im in imgs:
        t = im.copy()
        t.thumbnail((W, W))
        bg = Image.new("RGBA", (W, W), (120, 40, 70, 255))
        bg.alpha_composite(t, ((W - t.width) // 2, (W - t.height) // 2))
        tiles.append(bg)
    cols = 4
    rows = (len(tiles) + cols - 1) // cols
    S = Image.new("RGBA", (cols * W, rows * W), (0, 0, 0, 255))
    for i, t in enumerate(tiles):
        S.paste(t, ((i % cols) * W, (i // cols) * W))
    S.convert("RGB").save(ROOT / "tools" / "sheet.jpg", quality=85)


if __name__ == "__main__":
    only = sys.argv[1:]
    done = []
    for f, (nm, s, b, c) in CFG.items():
        if only and nm not in only:
            continue
        done.append((nm, process(RAW / f, nm, s, b, c)))
        print("ok", nm)
    sheet(done)
