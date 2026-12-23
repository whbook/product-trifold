"""用本机 Chrome 或 Edge 校验双面印稿；仅指定 --output 时保留 PDF。"""

import argparse
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import fitz  # PyMuPDF


ROOT = Path(__file__).resolve().parent
MM = 72 / 25.4
WIDTH, HEIGHT, BLEED = 420, 260, 10
FOLDS = (WIDTH / 3, WIDTH * 2 / 3)
MARGIN = (BLEED + 9) * MM  # 出血外留 1 mm 间隔、6 mm 角线和 2 mm 空白
MEDIA = fitz.Rect(0, 0, WIDTH * MM + 2 * MARGIN, HEIGHT * MM + 2 * MARGIN)
TRIM = MEDIA + (MARGIN, MARGIN, -MARGIN, -MARGIN)
PAPER = TRIM + (-BLEED * MM, -BLEED * MM, BLEED * MM, BLEED * MM)
CSS_PX = 72 / 96  # Chromium 把满版底色绘制到整 CSS 像素，纸张则单独取整。
ARTWORK = fitz.Rect(0, 0, round(PAPER.width / CSS_PX) * CSS_PX,
                    round(PAPER.height / CSS_PX) * CSS_PX)


def add_crop_marks(page):
    """角线与出血之间留 1 mm；折位仅作屏幕参考。"""
    marks = page.new_shape()
    gap = (BLEED + 1) * MM
    end = gap + 6 * MM
    for x, dx in ((TRIM.x0, -1), (TRIM.x1, 1)):
        for y, dy in ((TRIM.y0, -1), (TRIM.y1, 1)):
            marks.draw_line((x + dx * gap, y), (x + dx * end, y))
            marks.draw_line((x, y + dy * gap), (x, y + dy * end))
    marks.finish(width=0.25, color=(0, 0, 0, 1), closePath=False)
    marks.commit()


def get_browser():
    for name in ("google-chrome", "chromium", "chrome", "msedge",
                 r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                 r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if shutil.which(name):
            return name
    raise SystemExit("未找到 Chrome 或 Edge，请先将浏览器加入 PATH。")


def check_text(page):
    """以可提取文字的边界为准，位图内的文字仍需目检。"""
    spans = [span for block in page.get_text("dict", flags=0)["blocks"]
             for line in block.get("lines", []) for span in line["spans"]
             if span["text"].strip()]
    if not spans:
        raise ValueError("未检测到正文，请检查分页和字体加载")

    def gap(span):
        left, top, right, bottom = ((v - MARGIN) / MM for v in span["bbox"])
        return min(left, top, WIDTH - right, HEIGHT - bottom,
                   *(max(left - x, x - right) for x in FOLDS))

    closest = min(spans, key=gap)
    distance = gap(closest)
    if distance < 4.95:  # 容许 0.05 mm 字形边界舍入
        raise ValueError(f"文字距裁切线或折位仅 {distance:.2f} mm：{closest['text'][:25]}")
    return distance


def proof(browser, source, output):
    product = source.parent.name
    with TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        raw = Path(temp) / "raw.pdf"
        subprocess.run([
            browser, "--headless", "--disable-gpu", "--no-first-run",
            "--disable-extensions", "--disable-background-networking",
            f"--user-data-dir={temp}", "--virtual-time-budget=3500",
            "--no-pdf-header-footer", f"--print-to-pdf={raw}", source.as_uri(),
        ], check=True, timeout=60, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        with fitz.open(raw) as src, fitz.open() as pdf:
            if len(src) != 2:
                raise ValueError(f"{product}：预期 2 页，实际 {len(src)} 页")
            for i, original in enumerate(src):
                # Chromium 按设备单位取整。仅校正微小误差，拒绝误选 A4 等缩放稿。
                if max(abs(original.rect.width - PAPER.width),
                       abs(original.rect.height - PAPER.height)) > 0.3 * MM:
                    raise ValueError(f"{product}：打印画板不是 {WIDTH + 2 * BLEED} × {HEIGHT + 2 * BLEED} mm")
                page = pdf.new_page(width=MEDIA.width, height=MEDIA.height)
                # 去掉浏览器在画板右、下多出的不足一像素的白边，保留完整出血。
                page.show_pdf_page(PAPER, src, i, clip=ARTWORK, keep_proportion=False)
                page.set_bleedbox(PAPER)
                page.set_trimbox(TRIM)
                add_crop_marks(page)
            # 重读序列化后的页面框，检查真正交付的页面。
            data = pdf.tobytes(garbage=3, deflate=True)
            with fitz.open(stream=data, filetype="pdf") as result:
                for i, page in enumerate(result):
                    for actual, expected in ((page.mediabox, MEDIA), (page.trimbox, TRIM),
                                             (page.bleedbox, PAPER)):
                        if any(abs(a - b) > 0.01 for a, b in zip(actual, expected)):
                            raise ValueError(f"{product}：裁切框或出血框不符")
                    distance = check_text(page)
                    print(f"{product} {'AB'[i]}：裁切 {WIDTH}×{HEIGHT}，出血 {BLEED}，文字最小间距 {distance:.2f} mm")
            if output:
                (output / f"{product}.pdf").write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="另存到新目录，不覆盖旧稿")
    args = parser.parse_args()
    chrome = get_browser()
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
    for html in sorted((ROOT / "products").glob("*/index.html")):
        proof(chrome, html, args.output)
