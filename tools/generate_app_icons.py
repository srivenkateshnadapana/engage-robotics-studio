#!/usr/bin/env python3
"""
ENGAGE — THE YOUNGAGE | Cross-Platform Software Icon Generator

Generates one cohesive, crisp flagship software icon from the approved
`brand/Icon Watermark.png` (ZERO letterhead files!) across EVERY platform:
  1. Web / PWA (`brand/icons/`)
  2. Windows (.exe / .msi / Start Menu tiles) & macOS (.icns) (`src-tauri/icons/`)
  3. Android (.apk + Adaptive Icon + Play Store 512) (`platform_icons/android/`)
  4. iOS / iPadOS (.ipa / App Store 1024 opaque) (`platform_icons/ios/`)
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

WS = Path(__file__).resolve().parent.parent
SRC_MARK = WS / "brand" / "Icon Watermark.png"

OUT_WEB = WS / "brand" / "icons"
OUT_TAURI = WS / "src-tauri" / "icons"
OUT_ANDROID = WS / "platform_icons" / "android"
OUT_IOS = WS / "platform_icons" / "ios"


def load_trimmed_mark() -> Image.Image:
    im = Image.open(SRC_MARK).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    return im


def make_gradient_bg(size: int) -> Image.Image:
    """Clean studio white -> cool slate-white vertical gradient (enterprise look)."""
    grad = Image.new("RGBA", (size, size))
    px = grad.load()
    for y in range(size):
        t = y / max(1, size - 1)
        # Subtle enterprise white surface: #FFFFFF -> #EEF3F8
        r = int(round(255 - 17 * t))
        g = int(round(255 - 12 * t))
        b = int(round(255 - 7 * t))
        for x in range(size):
            px[x, y] = (r, g, b, 255)
    return grad


def draw_brand_accent_bar(canvas: Image.Image, bar_y: int, bar_h: int, bar_w: int, radius: int):
    """Subtle tri-color brand rule (Blue / Orange / Green) anchoring the icon."""
    draw = ImageDraw.Draw(canvas)
    x0 = (canvas.width - bar_w) // 2
    x1 = x0 + bar_w
    # Draw into temp mask for crisp rounded capsule
    mask = Image.new("L", canvas.size, 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([x0, bar_y, x1, bar_y + bar_h], radius=radius, fill=255)

    bar = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    s1 = x0 + int(bar_w * 0.42)
    s2 = x0 + int(bar_w * 0.72)
    bd.rectangle([x0, bar_y, s1, bar_y + bar_h], fill=(11, 112, 184, 255))    # ENGAGE Blue
    bd.rectangle([s1, bar_y, s2, bar_y + bar_h], fill=(243, 126, 32, 255))   # ENGAGE Orange
    bd.rectangle([s2, bar_y, x1, bar_y + bar_h], fill=(91, 159, 34, 255))    # ENGAGE Green
    canvas.paste(bar, (0, 0), mask)


def composite_mark(canvas: Image.Image, mark: Image.Image, scale_ratio: float, offset_y_ratio: float, add_shadow: bool = True):
    size = canvas.width
    target = int(round(size * scale_ratio))
    m = mark.copy()
    m.thumbnail((target, target), Image.Resampling.LANCZOS)
    mx = (size - m.width) // 2
    my = (size - m.height) // 2 + int(round(size * offset_y_ratio))

    if add_shadow:
        alpha = m.split()[3]
        shadow = Image.new("RGBA", (size, size), (15, 23, 42, 0))
        shadow_fill = Image.new("RGBA", m.size, (15, 23, 42, 42))
        shadow.paste(shadow_fill, (mx, my + max(2, int(size * 0.016))), alpha)
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=max(1, size * 0.018)))
        canvas.alpha_composite(shadow)

    canvas.alpha_composite(m, (mx, my))


def build_full_bleed_master(mark: Image.Image, size: int = 1024, mark_scale: float = 0.64, accent_bar: bool = True) -> Image.Image:
    """Opaque square icon (iOS AppIcon, Apple Touch Icon, PWA Maskable, Play Store)."""
    canvas = make_gradient_bg(size)
    # Soft corner vignette border glow (very subtle blue tint top-right)
    composite_mark(canvas, mark, scale_ratio=mark_scale, offset_y_ratio=-0.032 if accent_bar else 0.0, add_shadow=True)
    if accent_bar:
        draw_brand_accent_bar(
            canvas,
            bar_y=int(size * 0.855),
            bar_h=max(4, int(size * 0.034)),
            bar_w=int(size * 0.44),
            radius=int(size * 0.02),
        )
    return canvas.convert("RGB")


def build_squircle_master(mark: Image.Image, size: int = 1024) -> Image.Image:
    """Rounded squircle app icon with transparent outer corners (Windows, macOS, Favicon, PWA)."""
    ss = 2048  # 2x supersampling for razor-sharp anti-aliased edges
    pad = int(ss * 0.045)
    rect = [pad, pad, ss - pad, ss - pad]
    rad = int(ss * 0.215)

    # Soft outer drop shadow on transparent canvas
    out = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    sh_mask = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(sh_mask).rounded_rectangle(
        [pad, pad + int(ss * 0.014), ss - pad, ss - pad + int(ss * 0.014)],
        radius=rad,
        fill=72,
    )
    sh = Image.new("RGBA", (ss, ss), (15, 23, 42, 0))
    sh.putalpha(sh_mask)
    sh = sh.filter(ImageFilter.GaussianBlur(radius=int(ss * 0.020)))
    out.alpha_composite(sh)

    # Inner rounded card with clean studio gradient + crisp hairline border
    bg = make_gradient_bg(ss)
    composite_mark(bg, mark, scale_ratio=0.58, offset_y_ratio=-0.035, add_shadow=True)
    draw_brand_accent_bar(
        bg,
        bar_y=int(ss * 0.81),
        bar_h=int(ss * 0.030),
        bar_w=int(ss * 0.40),
        radius=int(ss * 0.018),
    )

    card_mask = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(card_mask).rounded_rectangle(rect, radius=rad, fill=255)
    out.paste(bg, (0, 0), card_mask)

    # Crisp subtle border ring (#CBD5E1)
    bd = ImageDraw.Draw(out)
    bd.rounded_rectangle(rect, radius=rad, outline=(203, 213, 225, 220), width=max(2, int(ss * 0.006)))

    return out.resize((size, size), Image.Resampling.LANCZOS)


def build_adaptive_foreground(mark: Image.Image, size: int = 432) -> Image.Image:
    """Android Adaptive Icon foreground: mark strictly inside center 62% safe zone."""
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    composite_mark(canvas, mark, scale_ratio=0.45, offset_y_ratio=-0.065, add_shadow=True)
    bar_h = max(6, int(size * 0.026))
    draw_brand_accent_bar(
        canvas,
        bar_y=int(size * 0.715),
        bar_h=bar_h,
        bar_w=int(size * 0.28),
        radius=bar_h // 2,
    )
    return canvas


def build_round_icon(full_bleed: Image.Image, size: int) -> Image.Image:
    ss = size * 2
    img = full_bleed.convert("RGBA").resize((ss, ss), Image.Resampling.LANCZOS)
    mask = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, ss - 1, ss - 1], fill=255)
    out = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out.resize((size, size), Image.Resampling.LANCZOS)


def main():
    for d in (OUT_WEB, OUT_TAURI, OUT_ANDROID, OUT_IOS):
        d.mkdir(parents=True, exist_ok=True)

    mark = load_trimmed_mark()
    master_opaque = build_full_bleed_master(mark, 1024, mark_scale=0.62, accent_bar=True)
    master_maskable = build_full_bleed_master(mark, 1024, mark_scale=0.52, accent_bar=True)
    master_squircle = build_squircle_master(mark, 1024)

    # --- 1. Web / PWA Icons ---
    master_opaque.save(OUT_WEB / "app-icon-master-1024.png", "PNG", optimize=True)
    master_squircle.save(OUT_WEB / "app-icon-squircle-1024.png", "PNG", optimize=True)
    master_squircle.resize((16, 16), Image.Resampling.LANCZOS).save(OUT_WEB / "favicon-16.png", "PNG", optimize=True)
    master_squircle.resize((32, 32), Image.Resampling.LANCZOS).save(OUT_WEB / "favicon-32.png", "PNG", optimize=True)
    master_squircle.resize((256, 256), Image.Resampling.LANCZOS).save(
        OUT_WEB / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)]
    )
    master_squircle.resize((192, 192), Image.Resampling.LANCZOS).save(OUT_WEB / "icon-192.png", "PNG", optimize=True)
    master_squircle.resize((512, 512), Image.Resampling.LANCZOS).save(OUT_WEB / "icon-512.png", "PNG", optimize=True)
    master_maskable.resize((512, 512), Image.Resampling.LANCZOS).save(OUT_WEB / "icon-maskable-512.png", "PNG", optimize=True)
    master_opaque.resize((180, 180), Image.Resampling.LANCZOS).save(OUT_WEB / "apple-touch-icon.png", "PNG", optimize=True)

    # --- 2. Windows & macOS Tauri Icons ---
    for fname, sz in [
        ("32x32.png", 32),
        ("64x64.png", 64),
        ("128x128.png", 128),
        ("128x128@2x.png", 256),
        ("icon.png", 512),
        ("StoreLogo.png", 50),
        ("Square30x30Logo.png", 30),
        ("Square44x44Logo.png", 44),
        ("Square71x71Logo.png", 71),
        ("Square89x89Logo.png", 89),
        ("Square107x107Logo.png", 107),
        ("Square142x142Logo.png", 142),
        ("Square150x150Logo.png", 150),
        ("Square284x284Logo.png", 284),
        ("Square310x310Logo.png", 310),
    ]:
        master_squircle.resize((sz, sz), Image.Resampling.LANCZOS).save(OUT_TAURI / fname, "PNG", optimize=True)

    master_squircle.resize((256, 256), Image.Resampling.LANCZOS).save(
        OUT_TAURI / "icon.ico",
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    try:
        master_squircle.save(OUT_TAURI / "icon.icns", format="ICNS")
    except Exception as exc:
        print("WARN: icon.icns skipped:", exc)

    # --- 3. Android Capacitor Icons (All densities + Adaptive + Play Store) ---
    fg_master = build_adaptive_foreground(mark, 432)
    res_dir = OUT_ANDROID / "res"
    for density, icon_px, fg_px in [
        ("mipmap-mdpi", 48, 108),
        ("mipmap-hdpi", 72, 162),
        ("mipmap-xhdpi", 96, 216),
        ("mipmap-xxhdpi", 144, 324),
        ("mipmap-xxxhdpi", 192, 432),
    ]:
        ddir = res_dir / density
        ddir.mkdir(parents=True, exist_ok=True)
        master_squircle.resize((icon_px, icon_px), Image.Resampling.LANCZOS).save(ddir / "ic_launcher.png", "PNG", optimize=True)
        build_round_icon(master_opaque, icon_px).save(ddir / "ic_launcher_round.png", "PNG", optimize=True)
        fg_master.resize((fg_px, fg_px), Image.Resampling.LANCZOS).save(ddir / "ic_launcher_foreground.png", "PNG", optimize=True)

    anydpi = res_dir / "mipmap-anydpi-v26"
    anydpi.mkdir(parents=True, exist_ok=True)
    adaptive_xml = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@color/ic_launcher_background"/>\n'
        '    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n'
        '</adaptive-icon>\n'
    )
    (anydpi / "ic_launcher.xml").write_text(adaptive_xml, encoding="utf-8")
    (anydpi / "ic_launcher_round.xml").write_text(adaptive_xml, encoding="utf-8")

    vals = res_dir / "values"
    vals.mkdir(parents=True, exist_ok=True)
    (vals / "ic_launcher_background.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<resources>\n'
        '    <color name="ic_launcher_background">#F8FAFC</color>\n'
        '</resources>\n',
        encoding="utf-8",
    )
    master_opaque.resize((512, 512), Image.Resampling.LANCZOS).save(OUT_ANDROID / "playstore-icon-512.png", "PNG", optimize=True)

    # --- 4. iOS / iPadOS Capacitor AppIcon (1024x1024 opaque RGB) ---
    master_opaque.save(OUT_IOS / "AppIcon-512@2x.png", "PNG", optimize=True)
    (OUT_IOS / "Contents.json").write_text(
        '{\n'
        '  "images" : [\n'
        '    {\n'
        '      "filename" : "AppIcon-512@2x.png",\n'
        '      "idiom" : "universal",\n'
        '      "platform" : "ios",\n'
        '      "size" : "1024x1024"\n'
        '    }\n'
        '  ],\n'
        '  "info" : {\n'
        '    "author" : "xcode",\n'
        '    "version" : 1\n'
        '  }\n'
        '}\n',
        encoding="utf-8",
    )

    print("SUCCESS: Generated all cross-platform icons!")
    print(f"  Web/PWA:     {len(list(OUT_WEB.glob('*')))} files")
    print(f"  Tauri/Win/Mac: {len(list(OUT_TAURI.glob('*')))} files")
    print(f"  Android:     {sum(1 for f in OUT_ANDROID.rglob('*') if f.is_file())} files")
    print(f"  iOS/iPadOS:  {len(list(OUT_IOS.glob('*')))} files")


if __name__ == "__main__":
    main()
