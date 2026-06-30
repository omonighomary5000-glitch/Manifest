"""
manifest_generator.py

Reusable function to generate a courier shipping manifest image (PNG)
from a set of inputs (sender, receiver, tracking number, dates, contents, status).

Usage:
    from manifest_generator import generate_manifest

    generate_manifest(
        tracking_number="SGX 8841 7723 0049",
        status="In Transit",
        sender={"name": "Daniel Whitmore", "address": "221B Marlow Street, Greenford",
                "city_country": "London, United Kingdom", "contact": "+44 20 7946 0958"},
        receiver={"name": "Aiko Tanaka", "address": "5-12 Sakura Heights, Shibuya",
                  "city_country": "Tokyo, Japan", "contact": "+81 3 4567 8910"},
        ship_date="26 JUN 2026",
        delivery_date="02 JUL 2026",
        service_type="Express Priority",
        contents=[
            {"qty": "2", "desc": "Consumer Electronics — Wireless Headphones", "weight": "1.4 kg", "value": "240.00"},
        ],
        output_path="manifest.png",
    )
"""

import random
from PIL import Image, ImageDraw, ImageFont

FD = "/usr/share/fonts/truetype/dejavu/"
DPI = 300

NAVY = (16, 42, 87)
BLUE = (24, 94, 178)
LIGHT_BLUE = (231, 241, 251)
MID_BLUE = (197, 222, 247)
GREY = (110, 118, 130)
DARK = (33, 38, 46)
GREEN = (28, 140, 88)
RED = (180, 50, 50)
AMBER = (190, 130, 20)
WHITE = (255, 255, 255)
LINE = (210, 218, 228)

STATUS_COLORS = {
    "in transit": GREEN,
    "delivered": GREEN,
    "pending": AMBER,
    "delayed": RED,
    "out for delivery": BLUE,
}


def _font(name, size):
    return ImageFont.truetype(FD + name, size)


def _text_w(draw, t, fnt):
    bbox = draw.textbbox((0, 0), t, font=fnt)
    return bbox[2] - bbox[0]


def _rrect(draw, xy, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def generate_manifest(
    tracking_number: str,
    status: str,
    sender: dict,
    receiver: dict,
    ship_date: str,
    delivery_date: str,
    service_type: str,
    contents: list,
    output_path: str,
    company_name: str = "SWIFT GLOBAL PARCEL EXPRESS",
    tagline: str = "INTERNATIONAL COURIER  •  EXPRESS LOGISTICS NETWORK",
    watermark_text: str = "SAMPLE  /  NON-OFFICIAL DOCUMENT",
    reference: str = "",
    origin_hub: str = "",
    destination_hub: str = "",
):
    """Generate a shipping manifest PNG and save it to output_path."""

    W, H = int(8.27 * DPI), int(7.55 * DPI)
    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img, "RGBA")

    f_logo = _font("DejaVuSans-Bold.ttf", 54)
    f_tagline = _font("DejaVuSans.ttf", 22)
    f_label_sm = _font("DejaVuSans-Bold.ttf", 19)
    f_value = _font("DejaVuSans.ttf", 26)
    f_value_b = _font("DejaVuSans-Bold.ttf", 26)
    f_section = _font("DejaVuSans-Bold.ttf", 28)
    f_big_track = _font("DejaVuSansMono-Bold.ttf", 40)
    f_small = _font("DejaVuSans.ttf", 18)
    f_status = _font("DejaVuSans-Bold.ttf", 30)
    f_table_h = _font("DejaVuSans-Bold.ttf", 20)
    f_table = _font("DejaVuSans.ttf", 20)
    f_footer = _font("DejaVuSans.ttf", 16)
    f_badge = _font("DejaVuSans-Bold.ttf", 17)
    f_qr_label = _font("DejaVuSans-Bold.ttf", 15)

    MARGIN = 90

    # ---------- Watermark ----------
    watermark_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(watermark_layer)
    wm_font = _font("DejaVuSans-Bold.ttf", 46)
    tw = _text_w(draw, watermark_text, wm_font)
    step_x, step_y = tw + 160, 230
    for y in range(-200, H + 200, step_y):
        offset = 0 if (y // step_y) % 2 == 0 else (tw + 160) // 2
        for x in range(-tw, W + tw, step_x):
            wd.text((x + offset, y), watermark_text, font=wm_font, fill=(16, 42, 87, 26))
    watermark_layer = watermark_layer.rotate(-28, center=(W // 2, H // 2), resample=Image.BICUBIC)
    img.paste(
        Image.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 255)), watermark_layer).convert("RGB"),
        (0, 0),
    )
    draw = ImageDraw.Draw(img, "RGBA")

    # ---------- Header ----------
    header_h = 230
    draw.rectangle([0, 0, W, header_h], fill=NAVY)
    draw.rectangle([0, header_h, W, header_h + 8], fill=BLUE)

    mark_cx, mark_cy = MARGIN + 45, header_h // 2
    draw.polygon(
        [(mark_cx - 45, mark_cy + 35), (mark_cx + 10, mark_cy - 40),
         (mark_cx + 45, mark_cy - 40), (mark_cx - 10, mark_cy + 35)],
        fill=WHITE,
    )
    draw.polygon(
        [(mark_cx - 10, mark_cy + 35), (mark_cx + 45, mark_cy - 40),
         (mark_cx + 65, mark_cy - 40), (mark_cx + 10, mark_cy + 35)],
        fill=BLUE,
    )

    draw.text((MARGIN + 110, 58), company_name, font=f_logo, fill=WHITE)
    draw.text((MARGIN + 113, 122), tagline, font=f_tagline, fill=(196, 213, 235))

    badge_w, badge_h = 300, 56
    bx2, by1 = W - MARGIN, 60
    bx1 = bx2 - badge_w
    _rrect(draw, [bx1, by1, bx2, by1 + badge_h], radius=8, fill=WHITE)
    draw.text(((bx1 + bx2) // 2, by1 + badge_h // 2), "PREMIUM EXPRESS SHIPPING", font=f_badge, fill=NAVY, anchor="mm")
    draw.text((bx2, by1 + badge_h + 30), "SHIPPING MANIFEST", font=f_tagline, fill=(210, 222, 240), anchor="rm")

    y = header_h + 45

    # ---------- Tracking strip ----------
    track_h = 130
    _rrect(draw, [MARGIN, y, W - MARGIN, y + track_h], radius=12, fill=LIGHT_BLUE, outline=MID_BLUE, width=2)
    draw.text((MARGIN + 35, y + 20), "TRACKING NUMBER", font=f_label_sm, fill=BLUE)
    draw.text((MARGIN + 35, y + 50), tracking_number, font=f_big_track, fill=NAVY)

    status_color = STATUS_COLORS.get(status.strip().lower(), BLUE)
    status_text = status.upper()
    st_w = _text_w(draw, status_text, f_status) + 80
    st_h = 56
    st_x2 = W - MARGIN - 35
    st_x1 = st_x2 - st_w
    st_y1 = y + (track_h - st_h) // 2
    _rrect(draw, [st_x1, st_y1, st_x2, st_y1 + st_h], radius=28, fill=status_color)
    draw.ellipse([st_x1 + 22, st_y1 + st_h // 2 - 7, st_x1 + 36, st_y1 + st_h // 2 + 7], fill=WHITE)
    draw.text((st_x1 + 50, st_y1 + st_h // 2), status_text, font=f_status, fill=WHITE, anchor="lm")

    y += track_h + 45

    # ---------- Sender / Receiver panels ----------
    panel_h = 220
    panel_gap = 35
    panel_w = (W - 2 * MARGIN - panel_gap) // 2

    def info_panel(x, y, w, h, title, info):
        _rrect(draw, [x, y, x + w, y + h], radius=10, outline=LINE, width=2, fill=WHITE)
        draw.rectangle([x, y, x + w, y + 56], fill=NAVY)
        draw.text((x + 24, y + 28), title, font=f_section, fill=WHITE, anchor="lm")
        rows = [
            ("FULL NAME", info.get("name", "")),
            ("ADDRESS", info.get("address", "")),
            ("CITY / COUNTRY", info.get("city_country", "")),
            ("CONTACT", info.get("contact", "")),
        ]
        ty = y + 75
        for label, value in rows:
            draw.text((x + 24, ty), label, font=f_label_sm, fill=GREY)
            ty += 24
            draw.text((x + 24, ty), value, font=f_value, fill=DARK)
            ty += 33

    info_panel(MARGIN, y, panel_w, panel_h, "SENDER", sender)
    info_panel(MARGIN + panel_w + panel_gap, y, panel_w, panel_h, "RECEIVER", receiver)

    y += panel_h + 45

    # ---------- QR + Barcode ----------
    code_row_h = 260
    _rrect(draw, [MARGIN, y, W - MARGIN, y + code_row_h], radius=10, outline=LINE, width=2, fill=WHITE)

    qr_size = 180
    qr_x = MARGIN + 50
    qr_y = y + (code_row_h - qr_size) // 2
    draw.rectangle([qr_x, qr_y, qr_x + qr_size, qr_y + qr_size], outline=DARK, width=3)

    def qr_finder(cx, cy, s):
        draw.rectangle([cx, cy, cx + s, cy + s], outline=DARK, width=4)
        pad = s // 4
        draw.rectangle([cx + pad, cy + pad, cx + s - pad, cy + s - pad], fill=DARK)

    fs = 44
    qr_finder(qr_x + 10, qr_y + 10, fs)
    qr_finder(qr_x + qr_size - fs - 10, qr_y + 10, fs)
    qr_finder(qr_x + 10, qr_y + qr_size - fs - 10, fs)

    random.seed(hash(tracking_number) % 10000)
    cell = 8
    start_x, start_y = qr_x + fs + 28, qr_y + fs + 28
    end_x, end_y = qr_x + qr_size - fs - 18, qr_y + qr_size - fs - 18
    for px in range(start_x, end_x, cell):
        for py in range(start_y, end_y, cell):
            if random.random() > 0.55:
                draw.rectangle([px, py, px + cell - 2, py + cell - 2], fill=DARK)

    draw.text((qr_x + qr_size // 2, qr_y + qr_size + 24), "SCAN TO TRACK", font=f_qr_label, fill=GREY, anchor="mm")

    div_x = qr_x + qr_size + 80
    draw.line([div_x, y + 35, div_x, y + code_row_h - 35], fill=LINE, width=2)

    bc_x1 = div_x + 70
    bc_x2 = W - MARGIN - 60
    bc_y1 = y + 60
    bc_y2 = y + 170
    random.seed((hash(tracking_number) + 1) % 10000)
    bx = bc_x1
    while bx < bc_x2:
        wbar = random.choice([3, 4, 6, 8, 10])
        if random.random() > 0.42:
            draw.rectangle([bx, bc_y1, bx + wbar, bc_y2], fill=DARK)
        bx += wbar + random.choice([3, 4, 5])

    draw.text(((bc_x1 + bc_x2) // 2, bc_y2 + 36), tracking_number.replace(" ", ""), font=f_value_b, fill=DARK, anchor="mm")
    draw.text(((bc_x1 + bc_x2) // 2, bc_y2 + 68), "AWB / WAYBILL BARCODE", font=f_qr_label, fill=GREY, anchor="mm")

    y += code_row_h + 45

    # ---------- Date / service strip ----------
    strip_h = 130
    seg_w = (W - 2 * MARGIN) // 3
    _rrect(draw, [MARGIN, y, W - MARGIN, y + strip_h], radius=10, fill=NAVY)

    def strip_seg(idx, label, value):
        x0 = MARGIN + idx * seg_w
        cx = x0 + seg_w // 2
        draw.text((cx, y + 36), label, font=f_label_sm, fill=(170, 195, 230), anchor="mm")
        draw.text((cx, y + 82), value, font=f_value_b, fill=WHITE, anchor="mm")
        if idx > 0:
            draw.line([x0, y + 20, x0, y + strip_h - 20], fill=(60, 88, 135), width=2)

    strip_seg(0, "SHIP DATE", ship_date)
    strip_seg(1, "ESTIMATED DELIVERY", delivery_date)
    strip_seg(2, "SERVICE TYPE", service_type)

    y += strip_h + 45

    # ---------- Contents table ----------
    draw.text((MARGIN, y), "PACKAGE CONTENTS SUMMARY", font=f_section, fill=NAVY)
    y += 48

    table_x1, table_x2 = MARGIN, W - MARGIN
    col_splits = [
        table_x1,
        table_x1 + 110,
        table_x1 + (table_x2 - table_x1 - 110) * 0.62 + 110,
        table_x1 + (table_x2 - table_x1 - 110) * 0.62 + 110 + 230,
        table_x2,
    ]
    headers = ["QTY", "DESCRIPTION", "WEIGHT", "VALUE (USD)"]
    row_h = 50
    header_h2 = 50

    _rrect(draw, [table_x1, y, table_x2, y + header_h2], radius=8, fill=MID_BLUE)
    for i, h in enumerate(headers):
        cx = (col_splits[i] + col_splits[i + 1]) // 2
        draw.text((cx, y + header_h2 // 2), h, font=f_table_h, fill=NAVY, anchor="mm")

    ry = y + header_h2
    total_weight = 0.0
    total_value = 0.0
    for i, item in enumerate(contents):
        fill = WHITE if i % 2 == 0 else (245, 248, 252)
        draw.rectangle([table_x1, ry, table_x2, ry + row_h], fill=fill)
        row = [item.get("qty", ""), item.get("desc", ""), item.get("weight", ""), item.get("value", "")]
        for j, val in enumerate(row):
            cx = (col_splits[j] + col_splits[j + 1]) // 2
            draw.text((cx, ry + row_h // 2), str(val), font=f_table, fill=DARK, anchor="mm")
        try:
            total_weight += float(str(item.get("weight", "0")).split()[0])
        except (ValueError, IndexError):
            pass
        try:
            total_value += float(str(item.get("value", "0")).replace(",", ""))
        except ValueError:
            pass
        ry += row_h

    draw.rectangle([table_x1, y, table_x2, ry], outline=LINE, width=2)
    for cx in col_splits[1:-1]:
        draw.line([cx, y, cx, ry], fill=LINE, width=1)

    total_h = 56
    _rrect(draw, [table_x1, ry, table_x2, ry + total_h], radius=0, fill=NAVY)
    draw.text((table_x1 + 24, ry + total_h // 2), "TOTAL DECLARED SHIPMENT", font=f_table_h, fill=WHITE, anchor="lm")
    draw.text(
        (table_x2 - 24, ry + total_h // 2),
        f"{total_weight:.1f} kg   •   USD {total_value:.2f}",
        font=f_table_h, fill=WHITE, anchor="rm",
    )

    y = ry + total_h + 55

    # ---------- Reference / signature ----------
    sig_h = 150
    col_w = (W - 2 * MARGIN - 40) // 2
    _rrect(draw, [MARGIN, y, MARGIN + col_w, y + sig_h], radius=10, outline=LINE, width=2)
    draw.text((MARGIN + 24, y + 20), "SHIPMENT REFERENCE", font=f_label_sm, fill=GREY)
    draw.text((MARGIN + 24, y + 50), reference or "—", font=f_value_b, fill=DARK)
    draw.text((MARGIN + 24, y + 95), f"Origin Hub: {origin_hub or '—'}", font=f_small, fill=GREY)
    draw.text((MARGIN + 24, y + 120), f"Destination Hub: {destination_hub or '—'}", font=f_small, fill=GREY)

    x2 = MARGIN + col_w + 40
    _rrect(draw, [x2, y, x2 + col_w, y + sig_h], radius=10, outline=LINE, width=2)
    draw.text((x2 + 24, y + 20), "AUTHORIZED SIGNATURE", font=f_label_sm, fill=GREY)
    draw.line([x2 + 24, y + 95, x2 + col_w - 24, y + 95], fill=LINE, width=2)
    draw.text((x2 + 24, y + 105), "Courier / Handling Agent", font=f_small, fill=GREY)

    y += sig_h + 40

    # ---------- Footer ----------
    draw.line([MARGIN, y, W - MARGIN, y], fill=LINE, width=2)
    y += 22
    draw.text(
        (MARGIN, y),
        f"{company_name.title()}  •  This is a fictional demo document generated for illustrative purposes only.",
        font=f_footer, fill=GREY,
    )
    y += 26
    draw.text(
        (MARGIN, y),
        "Not a real shipment. No real goods, persons, or addresses are associated with this manifest.",
        font=f_footer, fill=GREY,
    )

    img.save(output_path, dpi=(DPI, DPI))
    return output_path


if __name__ == "__main__":
    # Quick self-test
    generate_manifest(
        tracking_number="SGX 1234 5678 0099",
        status="In Transit",
        sender={
            "name": "Daniel Whitmore",
            "address": "221B Marlow Street, Greenford",
            "city_country": "London, United Kingdom",
            "contact": "+44 20 7946 0958",
        },
        receiver={
            "name": "Aiko Tanaka",
            "address": "5-12 Sakura Heights, Shibuya",
            "city_country": "Tokyo, Japan",
            "contact": "+81 3 4567 8910",
        },
        ship_date="26 JUN 2026",
        delivery_date="02 JUL 2026",
        service_type="Express Priority",
        contents=[
            {"qty": "2", "desc": "Consumer Electronics", "weight": "1.4 kg", "value": "240.00"},
            {"qty": "1", "desc": "Documents", "weight": "0.2 kg", "value": "0.00"},
        ],
        reference="REF-2026-SGX-66124",
        origin_hub="LON-INTL-04",
        destination_hub="NRT-INTL-12",
        output_path="test_output.png",
    )
    print("Generated test_output.png")
