from PIL import Image, ImageDraw, ImageFont


def make_icon():
    sizes = [256, 128, 64, 48, 32, 16]
    images = []

    for s in sizes:
        img = Image.new("RGBA", (s, s), (10, 10, 10, 255))
        draw = ImageDraw.Draw(img)

        pad = max(2, s // 16)
        draw.rounded_rectangle(
            [pad, pad, s - pad, s - pad],
            radius=max(4, s // 6),
            outline=(220, 38, 38, 255),
            width=max(2, s // 24),
        )

        bar_h = max(4, s // 7)
        draw.rectangle(
            [pad * 2, s - pad * 2 - bar_h, s - pad * 2, s - pad * 2],
            fill=(220, 38, 38, 255),
        )

        text = "D86"
        font = ImageFont.load_default()
        for font_name in ("arialbd.ttf", "DejaVuSans-Bold.ttf", "impact.ttf"):
            try:
                font = ImageFont.truetype(font_name, max(10, int(s * 0.36)))
                break
            except Exception:
                pass

        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        tx = (s - tw) // 2
        ty = (s - th) // 2 - max(2, s // 16)
        draw.text((tx, ty), text, fill=(245, 245, 245, 255), font=font)

        images.append(img)

    images[0].save(
        "icon.ico",
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=images[1:],
    )
    print("Saved icon.ico")


if __name__ == "__main__":
    make_icon()
