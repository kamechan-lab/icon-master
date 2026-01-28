from __future__ import annotations
import os
from dataclasses import dataclass
from typing import Optional, Tuple
from PIL import Image, ImageDraw, ImageFont
from .models import PlacementList

@dataclass
class ScreenLayout:
    columns: int = 4
    icon_size: int = 128
    gap: int = 24
    padding: int = 48
    bg_color: Tuple[int, int, int] = (245, 245, 245)
    label_color: Tuple[int, int, int] = (30, 30, 30)
    label_font_size: int = 22
    corner_radius: int = 28
    label_height: int = 34

def _load_font(size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "C:\\Windows\\Fonts\\meiryo.ttc",
        "C:\\Windows\\Fonts\\arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()

def _rounded_rect(draw: ImageDraw.ImageDraw, xy, r: int, fill):
    draw.rounded_rectangle(xy, radius=r, fill=fill)

def _placeholder_icon(app_name: str, size: int, corner_radius: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    _rounded_rect(d, (0, 0, size, size), corner_radius, fill=(220, 220, 220))

    font = _load_font(int(size * 0.45))
    letter = (app_name.strip()[:1] or "?").upper()
    bbox = d.textbbox((0, 0), letter, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((size - w) / 2, (size - h) / 2 - 6), letter, font=font, fill=(80, 80, 80))
    return img

def render_screen(
    placement: PlacementList,
    out_path: str,
    layout: ScreenLayout,
    icon_dir: Optional[str] = None,
) -> str:
    """
    背景サイズ:
      width  = (icon_size + gap) * columns - gap + 2*padding
      height = (icon_size + label_height + gap) * rows - gap + 2*padding
    rows は placement の max(row)+1 で決定。
    """
    if not placement.items:
        raise ValueError("placement.items is empty")

    cols = layout.columns
    max_row = max(it.row for it in placement.items)
    rows = max_row + 1

    cell_w = layout.icon_size
    cell_h = layout.icon_size + layout.label_height
    width = (cell_w + layout.gap) * cols - layout.gap + 2 * layout.padding
    height = (cell_h + layout.gap) * rows - layout.gap + 2 * layout.padding

    canvas = Image.new("RGB", (width, height), layout.bg_color)
    draw = ImageDraw.Draw(canvas)
    font = _load_font(layout.label_font_size)

    # row/col で配置
    for item in placement.items:
        if item.col >= cols:
            raise ValueError(f"col out of range: {item.col} (columns={cols})")

        x0 = layout.padding + item.col * (cell_w + layout.gap)
        y0 = layout.padding + item.row * (cell_h + layout.gap)

        icon_img = None
        if icon_dir:
            candidate = os.path.join(icon_dir, f"{item.app_name}.png")
            if os.path.exists(candidate):
                try:
                    icon_img = Image.open(candidate).convert("RGBA")
                    icon_img = icon_img.resize((layout.icon_size, layout.icon_size), Image.Resampling.LANCZOS)
                except Exception:
                    icon_img = None

        if icon_img is None:
            icon_img = _placeholder_icon(item.app_name, layout.icon_size, layout.corner_radius)

        canvas.paste(icon_img, (x0, y0), mask=icon_img)

        label = item.app_name
        if len(label) > 10:
            label = label[:9] + "…"

        bbox = draw.textbbox((0, 0), label, font=font)
        tw = bbox[2] - bbox[0]
        tx = x0 + (layout.icon_size - tw) / 2
        ty = y0 + layout.icon_size + 4
        draw.text((tx, ty), label, font=font, fill=layout.label_color)

    canvas.save(out_path, format="PNG")
    return out_path
