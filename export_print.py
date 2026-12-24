"""导出转曲四色印刷 PDF：出血、裁切线、套准、折位、色标。"""

import re
import shutil
import subprocess
import sys
import time
import zlib
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

import fitz
import numpy as np
import pikepdf
from PIL import Image, ImageCms

import print_proof

ROOT = Path(__file__).resolve().parent
MM = print_proof.MM
PRODUCTS = {
    "artwiki": "艺术维基",
    "touchdown": "触点通",
    "guanzhi": "观致",
    "aibook": "妙笔书生",
    "epochai": "AI数字编年史",
}
NAS = Path(r"\\longMaiNAS\设计文件\文化发展出版社三折页")
GS = Path(r"C:\Program Files\gs\gs10.03.1\bin\gswin64c.exe")
ICC = Path(r"C:\Windows\System32\spool\drivers\color\JapanColor2001Coated.icc")
FONT = ROOT / "shared" / "fonts" / "NotoSansSC-VF.ttf"
SLUG = 16  # 出血外留白，容纳角线、套准、折标和色标
MEDIA = fitz.Rect(0, 0, (print_proof.WIDTH + 2 * (print_proof.BLEED + SLUG)) * MM,
                  (print_proof.HEIGHT + 2 * (print_proof.BLEED + SLUG)) * MM)
SHIFT = (SLUG - 9) * MM  # print_proof 出血外原留 9 mm
REG = (1, 1, 1, 1)


def print_html(browser, html, dest):
    if dest.exists():
        dest.unlink()
    profile = dest.with_suffix(".profile")
    cmd = [
        browser, "--headless", "--disable-gpu", "--no-first-run",
        "--disable-extensions", "--disable-background-networking",
        f"--user-data-dir={profile}", "--virtual-time-budget=8000",
        "--no-pdf-header-footer", f"--print-to-pdf={dest}", html.as_uri(),
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    last, stable, deadline = -1, 0, time.time() + 120
    while time.time() < deadline:
        if dest.exists():
            size = dest.stat().st_size
            stable = stable + 1 if size > 1000 and size == last else 0
            last = size
            if stable >= 4:
                break
        time.sleep(0.4)
    subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not dest.exists() or dest.stat().st_size < 1000:
        raise RuntimeError(f"{html.parent.name}：Chrome 未能写出 PDF")


def add_print_marks(page, title, side):
    trim = print_proof.TRIM + (SHIFT, SHIFT, SHIFT, SHIFT)
    bleed = print_proof.PAPER + (SHIFT, SHIFT, SHIFT, SHIFT)
    marks = page.new_shape()
    gap, length = 1 * MM, 5 * MM
    for x, dx in ((trim.x0, -1), (trim.x1, 1)):
        for y, dy in ((trim.y0, -1), (trim.y1, 1)):
            marks.draw_line((x + dx * (print_proof.BLEED * MM + gap), y),
                            (x + dx * (print_proof.BLEED * MM + gap + length), y))
            marks.draw_line((x, y + dy * (print_proof.BLEED * MM + gap)),
                            (x, y + dy * (print_proof.BLEED * MM + gap + length)))
    fold_out = print_proof.BLEED * MM + gap
    for fold in print_proof.FOLDS:
        x = trim.x0 + fold * MM
        marks.draw_line((x, bleed.y0 - fold_out), (x, bleed.y0 - fold_out - 4 * MM))
        marks.draw_line((x, bleed.y1 + fold_out), (x, bleed.y1 + fold_out + 4 * MM))
    marks.finish(width=0.25, color=REG, closePath=False)

    radius = 2.1 * MM
    centers = (
        ((trim.x0 + trim.x1) / 2, bleed.y0 - 9.2 * MM),
        ((trim.x0 + trim.x1) / 2, bleed.y1 + 9.2 * MM),
        (bleed.x0 - 9.2 * MM, (trim.y0 + trim.y1) / 2),
        (bleed.x1 + 9.2 * MM, (trim.y0 + trim.y1) / 2),
    )
    for cx, cy in centers:
        marks.draw_circle((cx, cy), radius)
        marks.draw_line((cx - radius - 1.2 * MM, cy), (cx + radius + 1.2 * MM, cy))
        marks.draw_line((cx, cy - radius - 1.2 * MM), (cx, cy + radius + 1.2 * MM))
    marks.finish(width=0.3, color=REG, closePath=False)

    patches = ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1), REG)
    bar_w, bar_h = 6 * MM, 3.2 * MM
    x0 = (MEDIA.width - len(patches) * bar_w) / 2
    y0 = 3.2 * MM
    for i, color in enumerate(patches):
        marks.draw_rect(fitz.Rect(x0 + i * bar_w, y0, x0 + (i + 1) * bar_w, y0 + bar_h))
        marks.finish(color=color, fill=color, width=0)
    marks.commit()

    page.insert_font(fontname="slug", fontfile=str(FONT))
    label = f"{title}  {side}面    裁切 420×260 mm    出血 10 mm    折位 140 / 280 mm    四色转曲"
    page.insert_text((12 * MM, MEDIA.height - 4.2 * MM), label,
                     fontname="slug", fontsize=7, color=(0, 0, 0, 1))
    page.set_trimbox(trim)
    page.set_bleedbox(bleed)
    return trim, bleed


def assemble(raw, title, dest):
    with fitz.open(raw) as src, fitz.open() as proof:
        if len(src) != 2:
            raise RuntimeError(f"{title}：预期 2 页，实际 {len(src)} 页")
        for i, original in enumerate(src):
            if max(abs(original.rect.width - print_proof.PAPER.width),
                   abs(original.rect.height - print_proof.PAPER.height)) > 0.3 * MM:
                raise RuntimeError(f"{title}：打印画板尺寸不符")
            base = proof.new_page(width=print_proof.MEDIA.width, height=print_proof.MEDIA.height)
            base.show_pdf_page(print_proof.PAPER, src, i, clip=print_proof.ARTWORK, keep_proportion=False)
            print_proof.check_text(base)
        proof_bytes = proof.tobytes(garbage=3, deflate=True)
    with fitz.open(stream=proof_bytes, filetype="pdf") as proof, fitz.open() as pdf:
        for i in range(2):
            page = pdf.new_page(width=MEDIA.width, height=MEDIA.height)
            page.show_pdf_page(print_proof.MEDIA + (SHIFT, SHIFT, SHIFT, SHIFT), proof, i)
            add_print_marks(page, title, "AB"[i])
        dest.write_bytes(pdf.tobytes(garbage=3, deflate=True))


RGB_OP = re.compile(r"(-?\d*\.?\d+)\s+(-?\d*\.?\d+)\s+(-?\d*\.?\d+)\s+(rg|RG)\b")
GRAY_OP = re.compile(r"(-?\d*\.?\d+)\s+(g|G)\b")


def outline(src, dest):
    cmd = [
        str(GS), "-dSAFER", "-dBATCH", "-dNOPAUSE", "-dNOCACHE",
        "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.6", "-dNoOutputFonts",
        f"-sOutputFile={dest}", str(src),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if not dest.exists() or dest.stat().st_size < 1000:
        raise RuntimeError(f"Ghostscript 未写出转曲稿 {dest.name}")


def make_cmyk_transform(icc):
    return ImageCms.buildTransformFromOpenProfiles(
        ImageCms.createProfile("sRGB"), ImageCms.getOpenProfile(str(icc)),
        "RGB", "CMYK", renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC,
    )


def rgb_luma(rgb):
    r, g, b = rgb
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def use_k_only(rgb):
    """中性黑、深灰和近黑走单黑；彩色与浅色纸底仍按四色分色。"""
    chroma = max(rgb) - min(rgb)
    luma = rgb_luma(rgb)
    if chroma <= 16 and luma <= 210:
        return True
    return luma <= 48 and chroma <= 30


def k_from_rgb(rgb):
    return 1 - rgb_luma(rgb) / 255


def convert_cmyk(src, dest, icc):
    outlined = dest.with_name(dest.stem + "-outline.pdf")
    outline(src, outlined)
    xform = make_cmyk_transform(icc)

    @lru_cache(maxsize=8192)
    def rgb_to_cmyk(r, g, b):
        rgb = tuple(max(0, min(255, round(v * 255))) for v in (r, g, b))
        if use_k_only(rgb):
            return (0.0, 0.0, 0.0, k_from_rgb(rgb))
        px = ImageCms.applyTransform(Image.new("RGB", (1, 1), rgb), xform).getpixel((0, 0))
        return tuple(v / 255 for v in px)

    def convert_stream(data):
        text = data.decode("latin1")

        def repl_rgb(match):
            cmyk = rgb_to_cmyk(float(match.group(1)), float(match.group(2)), float(match.group(3)))
            op = "k" if match.group(4) == "rg" else "K"
            return "{:.4f} {:.4f} {:.4f} {:.4f} {}".format(*cmyk, op)

        def repl_gray(match):
            gray = max(0.0, min(1.0, float(match.group(1))))
            op = "k" if match.group(2) == "g" else "K"
            return "0 0 0 {:.4f} {}".format(1 - gray, op)

        return GRAY_OP.sub(repl_gray, RGB_OP.sub(repl_rgb, text)).encode("latin1")

    def write_image(obj, image, color_space):
        obj.write(zlib.compress(image.tobytes()), filter=pikepdf.Name("/FlateDecode"))
        obj.ColorSpace = color_space
        obj.BitsPerComponent = 8
        obj.Width, obj.Height = image.size
        if "/Decode" in obj:
            del obj.Decode

    def convert_image(obj):
        cs = obj.get("/ColorSpace")
        if cs in ("/DeviceCMYK", "/DeviceGray"):
            return
        image = pikepdf.PdfImage(obj).as_pil_image()
        if image.mode in ("1", "L"):
            return
        rgb = image.convert("RGB")
        arr = np.asarray(rgb)
        chroma = arr.max(axis=2).astype(np.int16) - arr.min(axis=2).astype(np.int16)
        luma = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
        if float((chroma <= 16).mean()) >= 0.995:
            gray = Image.fromarray(np.clip(np.rint(luma), 0, 255).astype(np.uint8), mode="L")
            write_image(obj, gray, pikepdf.Name.DeviceGray)
            return
        cmyk = ImageCms.applyTransform(rgb, xform)
        out = np.array(cmyk)
        k_mask = ((chroma <= 16) & (luma <= 210)) | ((luma <= 48) & (chroma <= 30))
        if np.any(k_mask):
            out[k_mask, 0] = 0
            out[k_mask, 1] = 0
            out[k_mask, 2] = 0
            out[k_mask, 3] = np.clip(np.rint(255 - luma[k_mask]), 0, 255).astype(np.uint8)
        write_image(obj, Image.fromarray(out, mode="CMYK"), pikepdf.Name.DeviceCMYK)

    def walk(resources, seen):
        if not resources or "/XObject" not in resources:
            return
        for obj in resources.XObject.values():
            if obj.objgen in seen:
                continue
            seen.add(obj.objgen)
            if obj.get("/Subtype") == "/Image":
                convert_image(obj)
            elif obj.get("/Subtype") == "/Form":
                obj.write(convert_stream(obj.read_bytes()))
                walk(obj.get("/Resources"), seen)

    with pikepdf.open(outlined) as pdf:
        seen = set()
        for page in pdf.pages:
            contents = page.Contents
            if isinstance(contents, pikepdf.Array):
                data = b"".join(item.read_bytes() for item in contents)
                page.Contents = pdf.make_stream(convert_stream(data))
            else:
                contents.write(convert_stream(contents.read_bytes()))
            walk(page.Resources, seen)
        pdf.save(dest)


def verify(path, title):
    expect_trim = print_proof.TRIM + (SHIFT, SHIFT, SHIFT, SHIFT)
    expect_bleed = print_proof.PAPER + (SHIFT, SHIFT, SHIFT, SHIFT)
    with fitz.open(path) as doc:
        if len(doc) != 2:
            raise RuntimeError(f"{title}：成品不是 2 页")
        for i, page in enumerate(doc):
            if page.get_fonts():
                raise RuntimeError(f"{title} {i+1}：仍含字体，未完成转曲")
            if page.get_text().strip():
                raise RuntimeError(f"{title} {i+1}：仍可提取文字，未完成转曲")
            for actual, expected in ((page.mediabox, MEDIA), (page.trimbox, expect_trim),
                                     (page.bleedbox, expect_bleed)):
                if any(abs(a - b) > 0.05 for a, b in zip(actual, expected)):
                    raise RuntimeError(f"{title} {i+1}：页面框不符 {actual} != {expected}")
    with pikepdf.open(path) as pdf:
        for obj in pdf.objects:
            if isinstance(obj, pikepdf.Stream) and obj.get("/Subtype") == "/Image":
                cs = str(obj.get("/ColorSpace"))
                if cs not in ("/DeviceCMYK", "/DeviceGray"):
                    raise RuntimeError(f"{title}：仍有非 CMYK 图像 {cs}")
            if isinstance(obj, pikepdf.Dictionary) and obj.get("/Type") == "/Font":
                raise RuntimeError(f"{title}：仍含字体对象")
    print(f"{title}：2 页，转曲，DeviceCMYK，裁切/出血框合格，{path.stat().st_size // 1024} KB")


def main():
    if not GS.exists():
        raise SystemExit("未找到 Ghostscript")
    if not ICC.exists():
        raise SystemExit("未找到 CMYK ICC")
    NAS.mkdir(parents=True, exist_ok=True)
    browser = print_proof.get_browser()
    local = ROOT / "preview" / "print-cmyk"
    local.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        temp = Path(temp)
        icc = temp / "cmyk.icc"
        shutil.copy(ICC, icc)
        for html in sorted((ROOT / "products").glob("*/index.html")):
            key = html.parent.name
            title = PRODUCTS[key]
            raw, marked, cmyk = temp / f"{key}-raw.pdf", temp / f"{key}-marks.pdf", temp / f"{key}.pdf"
            print_html(browser, html, raw)
            assemble(raw, title, marked)
            convert_cmyk(marked, cmyk, icc)
            verify(cmyk, title)
            name = f"{title}-三折页-转曲四色.pdf"
            shutil.copy2(cmyk, local / name)
            shutil.copy2(cmyk, NAS / name)
            print(f"已写入 {NAS / name}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(exc, file=sys.stderr)
        raise
