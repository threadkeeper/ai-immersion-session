"""
Generates the interactive corporate Microsoft-style PowerPoint deck for the
AI Immersion Session (10:00 - 15:00):
    presentations/Contoso-Pharma-AI-Immersion-Frontier-Session.pptx

Design principles:
- Clean, understated corporate Microsoft Fluent light theme (white canvas,
  #0078D4 Microsoft Blue, #242424 charcoal, #F3F2F1 subtle gray surfaces, Segoe UI).
- Bullet points ONLY — no dense paragraphs or fine print.
- Click-to-Reveal PowerPoint Animation (OOXML p:timing) on every discussion slide:
    * On slide entry: ONLY the slide Heading and Discussion Question appear.
    * On 1st click: Bullet points + Technology Visual appear together cleanly.
- Visual / product image embedded on every content slide (loaded from local
  gitignored `presentations/assets/` when available, with crisp placeholder fallback).
- Covers all 3 Streams (Stream A: Fabric IQ, Stream B: Foundry IQ,
  Stream C: GitHub Copilot vs Claude) + Threadlight / Agentic Loop.
- Generated *.pptx files and downloaded assets/ are gitignored so private
  speaker names, Golden Ticket QR links, and local media stay strictly local.

Usage:
    # Generic public build:
    uv run --with python-pptx python presentations/build_deck.py

    # Facilitator build with speaker names + private Golden Ticket QR code:
    uv run --with python-pptx --with "qrcode[pil]" --with pillow python presentations/build_deck.py \
        --lead-speaker "Lead" --co-speaker "Co-Lead" --golden-ticket-url "https://..."
"""

from __future__ import annotations

import argparse
import io
from pathlib import Path
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Corporate Microsoft Fluent Light Theme Palette
C_WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
C_CANVAS     = RGBColor(0xFF, 0xFF, 0xFF)
C_SURFACE    = RGBColor(0xF3, 0xF2, 0xF1)  # Fluent neutralLighter
C_BLUE       = RGBColor(0x00, 0x78, 0xD4)  # Microsoft Fluent Blue
C_BLUE_DARK  = RGBColor(0x00, 0x5A, 0x9E)
C_BLUE_TINT  = RGBColor(0xEF, 0xF6, 0xFC)  # Subtle soft blue callout
C_TEAL       = RGBColor(0x00, 0x82, 0x72)  # Fabric / Data accent
C_PURPLE     = RGBColor(0x5C, 0x2D, 0x91)  # Foundry / AI accent
C_ORANGE     = RGBColor(0xCA, 0x50, 0x10)  # Subtle warm highlight
C_RED_SOFT   = RGBColor(0xA4, 0x26, 0x2C)  # Understated Microsoft alert red
C_RED_TINT   = RGBColor(0xFD, 0xE7, 0xE9)
C_TEXT       = RGBColor(0x24, 0x24, 0x24)  # Primary charcoal
C_TEXT_BODY  = RGBColor(0x3B, 0x3A, 0x39)  # Secondary body
C_MUTED      = RGBColor(0x60, 0x5E, 0x5C)  # Subtle caption/footer
C_BORDER     = RGBColor(0xE1, 0xDF, 0xDD)  # Fluent neutralLight

FONT_TITLE = "Segoe UI Semibold"
FONT_BODY  = "Segoe UI"

ASSETS_DIR = Path(__file__).resolve().parent / "assets"

NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"


def set_white_bg(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = C_CANVAS


def add_rect(slide, left, top, width, height, fill_color, border_color=None, border_pt=0.75, rounded=False):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(st, Inches(left), Inches(top), Inches(width), Inches(height))
    if rounded:
        try:
            sh.adjustments[0] = 0.03
        except Exception:
            pass
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if border_color:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    return sh


def add_textbox(slide, left, top, width, height, text, font_size=14, color=C_TEXT,
                bold=False, font_name=FONT_BODY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_bullet_box(slide, left, top, width, height, bullets: list[str], font_size=15, color=C_TEXT_BODY):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)

    for idx, item in enumerate(bullets):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(12)
        p.line_spacing = 1.2
        r_dot = p.add_run()
        r_dot.text = "•  "
        r_dot.font.name = FONT_TITLE
        r_dot.font.size = Pt(font_size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = C_BLUE

        # Bold lead-in before colon if present
        if ":" in item:
            head, tail = item.split(":", 1)
            r1 = p.add_run()
            r1.text = head + ":"
            r1.font.name = FONT_TITLE
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = C_TEXT
            r2 = p.add_run()
            r2.text = tail
            r2.font.name = FONT_BODY
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = item
            r.font.name = FONT_BODY
            r.font.size = Pt(font_size)
            r.font.color.rgb = color
    return tb


def add_ms_logo_squares(slide, left, top, size=0.14, gap=0.03):
    """Minimal 4-square corporate Microsoft visual accent."""
    colors = [
        (0, 0, RGBColor(0xF2, 0x50, 0x22)),
        (1, 0, RGBColor(0x7F, 0xBA, 0x00)),
        (0, 1, RGBColor(0x00, 0xA4, 0xEF)),
        (1, 1, RGBColor(0xFF, 0xB9, 0x00)),
    ]
    for gx, gy, col in colors:
        add_rect(slide, left + gx * (size + gap), top + gy * (size + gap), size, size, col, rounded=False)


def add_footer(slide, page_num: int, total_pages: int) -> None:
    add_rect(slide, 0.55, 7.05, 12.23, 0.015, C_BORDER, rounded=False)
    add_textbox(
        slide, 0.55, 7.12, 8.5, 0.28,
        "Microsoft AI Immersion Session  |  Interactive Frontier & Hands-On Labs",
        font_size=9.5, color=C_MUTED
    )
    add_textbox(
        slide, 11.4, 7.12, 1.38, 0.28,
        f"{page_num} / {total_pages}",
        font_size=9.5, color=C_MUTED, align=PP_ALIGN.RIGHT
    )


def add_fitted_image(slide, img_path: Path, box_left: float, box_top: float, box_w: float, box_h: float, caption: str = ""):
    """Embed an image centered inside a clean light frame without distortion. Returns created shapes."""
    shapes = []
    frame = add_rect(slide, box_left, box_top, box_w, box_h, C_SURFACE, border_color=C_BORDER, border_pt=1.0, rounded=True)
    shapes.append(frame)

    pad = 0.14
    cap_h = 0.32 if caption else 0.0
    avail_w = box_w - 2 * pad
    avail_h = box_h - 2 * pad - cap_h

    if img_path and img_path.exists():
        with Image.open(img_path) as im:
            iw, ih = im.size
        img_ratio = iw / float(ih)
        box_ratio = avail_w / float(avail_h)
        if img_ratio > box_ratio:
            draw_w = avail_w
            draw_h = avail_w / img_ratio
        else:
            draw_h = avail_h
            draw_w = avail_h * img_ratio
        dx = box_left + pad + (avail_w - draw_w) / 2.0
        dy = box_top + pad + (avail_h - draw_h) / 2.0
        pic = slide.shapes.add_picture(str(img_path), Inches(dx), Inches(dy), width=Inches(draw_w), height=Inches(draw_h))
        shapes.append(pic)
    else:
        ph = add_textbox(
            slide, box_left + 0.3, box_top + box_h / 2 - 0.3, box_w - 0.6, 0.6,
            f"[Visual: {caption or 'Product Architecture'}]",
            font_size=12, color=C_MUTED, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
        )
        shapes.append(ph)

    if caption:
        cap = add_textbox(
            slide, box_left + 0.14, box_top + box_h - 0.34, box_w - 0.28, 0.28,
            caption, font_size=9.5, color=C_MUTED, align=PP_ALIGN.CENTER
        )
        shapes.append(cap)

    return shapes


def add_click_reveal_animation(slide, reveal_shapes: list) -> None:
    """
    Inject valid PowerPoint OOXML <p:timing> so `reveal_shapes` stay hidden on
    slide entry (only Heading + Question visible) and fade in together on Click #1.
    """
    sp_ids = [str(sh.shape_id) for sh in reveal_shapes]
    if not sp_ids:
        return

    c_id = 1

    def next_id() -> str:
        nonlocal c_id
        c_id += 1
        return str(c_id)

    effect_pars = []
    bld_entries = []
    for idx, spid in enumerate(sp_ids):
        node_type = "clickEffect" if idx == 0 else "withEffect"
        p_id = next_id()
        set_id = next_id()
        anim_id = next_id()
        effect_pars.append(f"""
          <p:par>
            <p:cTn id="{p_id}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="{node_type}">
              <p:stCondLst><p:cond delay="0"/></p:stCondLst>
              <p:childTnLst>
                <p:set>
                  <p:cBhvr>
                    <p:cTn id="{set_id}" dur="1" fill="hold">
                      <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                    </p:cTn>
                    <p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>
                    <p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>
                  </p:cBhvr>
                  <p:to><p:strVal val="visible"/></p:to>
                </p:set>
                <p:animEffect transition="in" filter="fade">
                  <p:cBhvr>
                    <p:cTn id="{anim_id}" dur="350"/>
                    <p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>
                  </p:cBhvr>
                </p:animEffect>
              </p:childTnLst>
            </p:cTn>
          </p:par>""")
        bld_entries.append(f'<p:bldP spid="{spid}" grpId="0"/>')

    timing_xml = f"""
    <p:timing xmlns:p="{NS_P}" xmlns:a="{NS_A}">
      <p:tnLst>
        <p:par>
          <p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">
            <p:childTnLst>
              <p:seq concurrent="1" nextAc="seek">
                <p:cTn id="{next_id()}" dur="indefinite" nodeType="mainSeq">
                  <p:childTnLst>
                    <p:par>
                      <p:cTn id="{next_id()}" fill="hold">
                        <p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>
                        <p:childTnLst>
                          <p:par>
                            <p:cTn id="{next_id()}" fill="hold">
                              <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                              <p:childTnLst>
                                {"".join(effect_pars)}
                              </p:childTnLst>
                            </p:cTn>
                          </p:par>
                        </p:childTnLst>
                      </p:cTn>
                    </p:par>
                  </p:childTnLst>
                </p:cTn>
                <p:prevCondLst>
                  <p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond>
                </p:prevCondLst>
                <p:nextCondLst>
                  <p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond>
                </p:nextCondLst>
              </p:seq>
            </p:childTnLst>
          </p:cTn>
        </p:par>
      </p:tnLst>
      <p:bldLst>
        {"".join(bld_entries)}
      </p:bldLst>
    </p:timing>
    """
    timing_el = etree.fromstring(timing_xml)
    slide._element.append(timing_el)


def set_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def add_interactive_slide(
    prs: Presentation,
    page_num: int,
    total_pages: int,
    section_label: str,
    title: str,
    question_tag: str,
    question_text: str,
    bullets: list[str],
    image_filename: str,
    image_caption: str,
    speaker_notes: str,
    accent_color=C_BLUE,
) -> None:
    """
    Corporate Microsoft light discussion slide:
    - Always visible on entry: Heading + Discussion Question
    - Revealed on Click #1: Bullet points (left) + Technology Visual (right)
    """
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_bg(slide)

    # Subtle Microsoft top accent bar
    add_rect(slide, 0, 0, 13.333, 0.07, accent_color, rounded=False)

    # VISIBLE ON ENTRY: Section kicker + Heading
    add_textbox(slide, 0.55, 0.26, 9.0, 0.28, section_label.upper(), font_size=10, color=accent_color, bold=True, font_name=FONT_TITLE)
    add_textbox(slide, 0.55, 0.52, 12.2, 0.55, title, font_size=26, color=C_TEXT, bold=True, font_name=FONT_TITLE)

    # VISIBLE ON ENTRY: Clean Discussion Question callout
    is_debate = "NO RIGHT ANSWER" in question_tag.upper() or "BREAK OR BREACH" in question_tag.upper()
    q_fill = C_RED_TINT if is_debate else C_BLUE_TINT
    q_bar = C_RED_SOFT if is_debate else accent_color
    add_rect(slide, 0.55, 1.20, 12.23, 1.38, q_fill, border_color=C_BORDER, border_pt=0.75, rounded=False)
    add_rect(slide, 0.55, 1.20, 0.09, 1.38, q_bar, rounded=False)
    add_textbox(slide, 0.80, 1.30, 11.7, 0.26, question_tag.upper(), font_size=9.5, color=q_bar, bold=True, font_name=FONT_TITLE)
    add_textbox(
        slide, 0.80, 1.56, 11.75, 0.94,
        f"“{question_text}”",
        font_size=17.5, color=C_TEXT, bold=True, font_name=FONT_TITLE, anchor=MSO_ANCHOR.MIDDLE
    )

    # REVEALED ON CLICK #1: Left Bullet Panel + Right Technology Visual
    reveal_shapes = []

    # Left bullet area (clean, zero clutter)
    bullet_card = add_rect(slide, 0.55, 2.82, 5.75, 3.98, C_WHITE, border_color=C_BORDER, border_pt=0.75, rounded=True)
    bullet_hdr = add_textbox(slide, 0.78, 2.98, 5.3, 0.32, "KEY TAKEAWAYS", font_size=10, color=C_MUTED, bold=True, font_name=FONT_TITLE)
    bullet_box = add_bullet_box(slide, 0.76, 3.36, 5.35, 3.32, bullets, font_size=14.5)
    reveal_shapes.extend([bullet_card, bullet_hdr, bullet_box])

    # Right visual area (authentic product screenshot / architecture diagram)
    img_path = ASSETS_DIR / image_filename if image_filename else None
    pic_shapes = add_fitted_image(slide, img_path, 6.55, 2.82, 6.23, 3.98, caption=image_caption)
    reveal_shapes.extend(pic_shapes)

    add_click_reveal_animation(slide, reveal_shapes)
    add_footer(slide, page_num, total_pages)
    set_notes(slide, speaker_notes)


def build_presentation(
    output_path: Path,
    golden_ticket_url: str = "",
    lead_speaker: str = "Lead Facilitator",
    co_speaker: str = "Co-Facilitator",
    opening_partner: str = "Opening Partner",
) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    total_pages = 15

    # =========================================================================
    # SLIDE 1: CLEAN CORPORATE MICROSOFT TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_bg(s1)
    add_rect(s1, 0, 0, 13.333, 0.12, C_BLUE, rounded=False)
    add_rect(s1, 9.25, 0.12, 4.083, 7.38, C_SURFACE, rounded=False)
    add_rect(s1, 9.25, 0.12, 0.02, 7.38, C_BORDER, rounded=False)

    add_ms_logo_squares(s1, 0.75, 0.85, size=0.18, gap=0.04)
    add_textbox(s1, 1.28, 0.86, 5.5, 0.36, "Microsoft  |  AI Immersion Session", font_size=14, color=C_MUTED, bold=True, font_name=FONT_TITLE)

    add_textbox(
        s1, 0.75, 1.85, 8.1, 1.8,
        "From “Break or Breach”\nto the Frontier Enterprise",
        font_size=38, color=C_TEXT, bold=True, font_name=FONT_TITLE
    )
    add_textbox(
        s1, 0.75, 3.75, 8.0, 0.95,
        "Microsoft IQ · Frontier 2026 Stack · Threadlight Agentic Loop ·\nLive Fabric IQ, Foundry IQ & GitHub Copilot vs Claude Labs",
        font_size=16, color=C_MUTED
    )
    add_rect(s1, 0.75, 5.15, 7.8, 0.95, C_BLUE_TINT, border_color=C_BORDER, border_pt=0.75)
    add_rect(s1, 0.75, 5.15, 0.08, 0.95, C_BLUE, rounded=False)
    add_textbox(
        s1, 1.0, 5.28, 7.35, 0.70,
        "Format Rule: Every slide starts with a single question.\nDebate first — click to reveal takeaways & visuals.",
        font_size=13.5, color=C_TEXT, bold=True, font_name=FONT_TITLE, anchor=MSO_ANCHOR.MIDDLE
    )

    # Right column clean visual summary
    add_textbox(s1, 9.60, 0.90, 3.4, 0.35, "TODAY'S SESSION (10:00 – 15:00)", font_size=11, color=C_BLUE, bold=True, font_name=FONT_TITLE)
    overview_bullets = [
        "Opening & Frontier Convo (30m): 4 IQs & 6 Frontier shifts",
        "Stream A · Fabric IQ (40m): Ontology, Graph & Agents",
        "Agentic Loop / Threadlight * (50m): Pilot to Production",
        "Stream B · Foundry IQ * (45m): SOP KB & Multi-Agent",
        "Hands-On Labs * (45m): Stream A, B, or C (Copilot vs Claude)",
    ]
    add_bullet_box(s1, 9.55, 1.45, 3.5, 4.7, overview_bullets, font_size=13)
    add_textbox(s1, 9.60, 6.25, 3.4, 0.55, f"Facilitators: {opening_partner}, {lead_speaker} & {co_speaker}", font_size=11.5, color=C_MUTED, bold=True)
    add_footer(s1, 1, total_pages)
    set_notes(s1, (
        "WELCOME (2 min): Establish the interactive ground rule immediately. "
        "No passive death-by-PowerPoint: every slide opens with ONLY the heading and a question. "
        "Pause for discussion before clicking to reveal the bullet points and product visual."
    ))

    # =========================================================================
    # SLIDE 2: 10:00 – 15:00 AGENDA (30m BREAK + 60m LUNCH, NO BREAK BEFORE LABS)
    # =========================================================================
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_bg(s2)
    add_rect(s2, 0, 0, 13.333, 0.07, C_BLUE, rounded=False)
    add_textbox(s2, 0.55, 0.26, 9.0, 0.28, "SESSION SCHEDULE  ·  10:00 – 15:00 (5 HOURS)", font_size=10, color=C_BLUE, bold=True, font_name=FONT_TITLE)
    add_textbox(s2, 0.55, 0.52, 12.2, 0.55, "Agenda — Interactive Conversation, Deep Dives & Live Labs", font_size=26, color=C_TEXT, bold=True, font_name=FONT_TITLE)

    agenda_rows = [
        ("10:00 – 10:30", "30 min", "Part 1 · Opening & Frontier Conversation (Break or Breach · 4 IQs · 6 Frontier Topics)", f"{opening_partner} & {lead_speaker}", False),
        ("10:30 – 11:00", "30 min", "Morning Break & Golden Ticket Check-In", "All", True),
        ("11:00 – 11:40", "40 min", "Stream A · Microsoft Fabric IQ Deep Dive (Ontology, Graph, Data & Ops Agents)", lead_speaker, False),
        ("11:40 – 12:30", "50 min", "Agentic Loop (a.k.a. Threadlight) — Spec to Production Deep Dive *", co_speaker, False),
        ("12:30 – 13:30", "60 min", "Lunch Break", "All", True),
        ("13:30 – 14:15", "45 min", "Stream B · Microsoft Foundry IQ Live Demo (SOP KB, Multi-Agent & Guardrails) *", lead_speaker, False),
        ("14:15 – 15:00", "45 min", "Hands-On Labs (Choose: A · Fabric IQ | B · Foundry IQ | C · GitHub Copilot vs Claude) *", f"{lead_speaker} & {co_speaker}", False),
    ]

    # Table header
    y_pos = 1.30
    add_rect(s2, 0.55, y_pos, 12.23, 0.44, C_BLUE, rounded=False)
    add_textbox(s2, 0.70, y_pos + 0.08, 1.7, 0.30, "TIME", 11, C_WHITE, True, FONT_TITLE)
    add_textbox(s2, 2.45, y_pos + 0.08, 1.0, 0.30, "DURATION", 11, C_WHITE, True, FONT_TITLE)
    add_textbox(s2, 3.55, y_pos + 0.08, 7.0, 0.30, "SESSION BLOCK", 11, C_WHITE, True, FONT_TITLE)
    add_textbox(s2, 10.65, y_pos + 0.08, 2.0, 0.30, "SPEAKER", 11, C_WHITE, True, FONT_TITLE)

    for idx, (t_str, dur, topic, spk, is_brk) in enumerate(agenda_rows):
        ry = y_pos + 0.48 + idx * 0.68
        is_focus = topic.endswith("*")
        row_bg = C_SURFACE if is_brk else (C_BLUE_TINT if is_focus else C_WHITE)
        add_rect(s2, 0.55, ry, 12.23, 0.62, row_bg, border_color=C_BORDER, border_pt=0.75, rounded=False)
        if is_focus:
            add_rect(s2, 0.55, ry, 0.07, 0.62, C_BLUE, rounded=False)
        txt_col = C_MUTED if is_brk else C_TEXT
        add_textbox(s2, 0.70, ry + 0.16, 1.7, 0.32, t_str, 12, C_BLUE_DARK if not is_brk else C_MUTED, True, FONT_TITLE)
        add_textbox(s2, 2.45, ry + 0.16, 1.0, 0.32, dur, 11.5, txt_col, False)
        add_textbox(s2, 3.55, ry + 0.16, 7.0, 0.34, topic, 12.5, txt_col, not is_brk, FONT_TITLE if not is_brk else FONT_BODY)
        add_textbox(s2, 10.65, ry + 0.16, 2.0, 0.32, spk, 12, C_BLUE if not is_brk else C_MUTED, not is_brk, FONT_TITLE)

    add_textbox(
        s2, 0.55, 6.62, 12.2, 0.34,
        "* Core deep-dive & hands-on focus sessions (runs straight from Foundry IQ into Hands-On Labs with no afternoon break).",
        font_size=11, color=C_MUTED
    )
    add_footer(s2, 2, total_pages)
    set_notes(s2, (
        "AGENDA NOTES: 10:00–10:30 Opening & Frontier Conversation, then straight into a 30-min break (10:30–11:00) so attendees can grab coffee & redeem Golden Tickets. "
        "11:00–12:30 Fabric IQ (40m) followed directly by Agentic Loop / Threadlight (50m), then a full 60-min lunch (12:30–13:30). "
        "13:30–15:00 Foundry IQ Live Demo (45m) straight into GitHub Copilot vs Claude & Hands-On Labs (45m) with no break in between."
    ))

    # =========================================================================
    # SLIDE 3: BREAK OR BREACH OPENER (CROWDSTRIKE NOV 2026)
    # =========================================================================
    add_interactive_slide(
        prs, 3, total_pages,
        section_label=f"Opening Provocation  ·  {opening_partner} & {lead_speaker}",
        title="Entering the “Break or Breach” Era",
        question_tag="No Right Answer · Opening Debate",
        question_text="When AI finds a critical zero-day tonight, do you patch at machine speed and risk breaking production—or wait for change control and risk a 3-hour breach?",
        bullets=[
            "300% CVE surge: ~17,000 CVEs in 2026 (25% of all CVEs ever logged)",
            "Collapsed patch windows: 30-day cycles shrunk to <3-hour autonomous attacks",
            "Agent State adversaries: Offensive frameworks (12,000+ forks) chain bugs automatically",
            "Defender mandate: Human-speed tickets cannot outrun machine-speed agents",
        ],
        image_filename="break_or_breach_chart.png",
        image_caption="CrowdStrike CEO George Kurtz (Nov 24, 2026): CVE Velocity & Patch Compression",
        speaker_notes="Pause on the question first! Ask the room what their current production patch window is today before clicking to reveal the CrowdStrike Nov 24, 2026 stats.",
        accent_color=C_RED_SOFT,
    )

    # =========================================================================
    # SLIDES 4–7: MICROSOFT IQ ECOSYSTEM (4 SLIDES — ONE PER IQ)
    # =========================================================================
    add_interactive_slide(
        prs, 4, total_pages,
        section_label="Microsoft IQ Ecosystem (1 of 4)",
        title="Work IQ — Organizational & Collaboration Context",
        question_tag="No Right Answer · Room Debate",
        question_text="If Work IQ reads Teams chats, emails, and meetings to flag project risks early, where does helpful context end and employee surveillance begin?",
        bullets=[
            "Ecosystem fit: Microsoft 365, Teams, Outlook, SharePoint & Microsoft Graph",
            "Living memory: Captures decisions, owners, and commitments outside tickets",
            "Delegated identity: Strict Entra ID & Purview permissions per signed-in user",
            "2026 Outlook DLP: Blocks untrusted external emails from grounding Copilot",
        ],
        image_filename="official_work_iq_layers.png",
        image_caption="Microsoft Learn — Work IQ Data, Context & Skills/Tools Architecture",
        speaker_notes="Wait for 2-3 opinions on surveillance vs productivity before clicking. Highlight external-sender Purview DLP blocking indirect prompt injection.",
        accent_color=C_BLUE,
    )

    add_interactive_slide(
        prs, 5, total_pages,
        section_label="Microsoft IQ Ecosystem (2 of 4)",
        title="Fabric IQ — Unified Operational Truth & Ontology",
        question_tag="Operational Reality · Discussion",
        question_text="If Finance and Supply Chain define 'available inventory' differently today, what happens when an autonomous AI agent acts on the wrong definition?",
        bullets=[
            "Ecosystem fit: Microsoft Fabric, OneLake, Semantic Models, Eventhouse & Graph",
            "Ontology layer: Maps business entities (Site, Batch, Shipment, Customer) once",
            "Auditable Graph GQL: Deterministic multi-hop answers instead of LLM guesswork",
            "Data & Ops Agents: Natural-language Q&A + live real-time anomaly alerts",
        ],
        image_filename="official_fabric_iq_layers.png",
        image_caption="Microsoft Learn — Fabric IQ Unified Data, Semantic & Operational Layers",
        speaker_notes="Ask BI/Data leads how many conflicting definitions exist today. Preview Stream A (10:30) where we build this live!",
        accent_color=C_TEAL,
    )

    add_interactive_slide(
        prs, 6, total_pages,
        section_label="Microsoft IQ Ecosystem (3 of 4)",
        title="Foundry IQ — Governed Enterprise Knowledge & Reasoning",
        question_tag="No Right Answer · Accountability Debate",
        question_text="When an AI agent cites an outdated SOP and triggers an operational error, who is accountable—IT, the Business Owner, or the AI platform?",
        bullets=[
            "Ecosystem fit: Microsoft Foundry, Azure AI Search Knowledge Bases & Purview",
            "Agentic Retrieval: Hybrid vector + semantic search with mandatory citations",
            "Zero-key security: Entra ID RBAC, Managed Identity & Prompt Injection Shields",
            "Multi-agent orchestration: Supervisor + specialist agents with human sign-off",
        ],
        image_filename="official_foundry_iq_arch.png",
        image_caption="Microsoft Learn — Foundry IQ / Azure AI Search Agentic Retrieval Architecture",
        speaker_notes="Push on accountability in regulated environments! Preview Stream B (12:40) where we run a live prompt-injection red-team test.",
        accent_color=C_PURPLE,
    )

    add_interactive_slide(
        prs, 7, total_pages,
        section_label="Microsoft IQ Ecosystem (4 of 4)",
        title="Web IQ — Grounded External World Signals via MCP",
        question_tag="Security Boundary · Discussion",
        question_text="Should internal enterprise agents ever blend live public web signals (port strikes, regulatory alerts, new CVEs) with confidential internal data?",
        bullets=[
            "Ecosystem fit: Microsoft Web IQ grounding exposed via Model Context Protocol",
            "Outside-in context: Live regulatory bulletins, weather, strikes & zero-day CVEs",
            "Cited retrieval: Returns live URLs rather than stale model training weights",
            "Complete 4-IQ stack: Work + Fabric + Foundry + Web in one intelligence layer",
        ],
        image_filename="official_web_iq_citations.png",
        image_caption="Microsoft Learn — Grounded Live Web Retrieval with Verifiable Citations",
        speaker_notes="Ask Security leads whether they'd allow domain-allowlisted Web IQ via MCP. Summarize how all 4 IQs combine into one intelligence layer.",
        accent_color=C_BLUE,
    )

    # =========================================================================
    # SLIDES 8–13: WHAT THE MICROSOFT FRONTIER LOOKS LIKE RIGHT NOW (6 SLIDES)
    # =========================================================================
    add_interactive_slide(
        prs, 8, total_pages,
        section_label="Microsoft Frontier Right Now (1 of 6)",
        title="Autopilot — Your Cloud-Hosted Digital Teammate",
        question_tag="No Right Answer · Leadership Debate",
        question_text="Would you give a digital teammate its own Entra identity, mailbox, and calendar today—and which recurring task would you let it run while you sleep?",
        bullets=[
            "Persistent cloud agent: Own workplace identity, memory, mailbox & sandboxed PC",
            "Proactive routines: Tracks threads, chases updates & resumes work days later",
            "No privilege creep: Strictly scoped to the user's authorized Microsoft 365 data",
            "Teams approval gate: Pings you 1:1 before sending, sharing, or deleting",
        ],
        image_filename="autopilot_diagram.png",
        image_caption="Microsoft Copilot Autopilot (Frontier Preview, Sept–Nov 2026)",
        speaker_notes="Clarify: this is Copilot Autopilot (formerly Project Scout), not Windows Autopilot imaging! Ask 2 people what recurring grind they'd delegate.",
        accent_color=C_BLUE,
    )

    add_interactive_slide(
        prs, 9, total_pages,
        section_label="Microsoft Frontier Right Now (2 of 6)",
        title="Agent 365 Business Analytics — AI Observability & FinOps",
        question_tag="CTO / CFO Tension · Discussion",
        question_text="Can IT prove in real dollars which AI tools deliver assisted hours vs shelfware—and if teams use unsanctioned AI tools that work, do you ban or govern them?",
        bullets=[
            "Ignite 2026 launch: Unified AI observability across Microsoft & 3rd-party AI",
            "Value & ROI tracking: Assisted hours, dollar value, exception & success rates",
            "Spend forecasting: What-if scenarios, budget alerts & model tier controls",
            "One shared plane: IT lifecycle, Security posture & CFO FinOps in one view",
        ],
        image_filename="official_a365_biz_analytics.png",
        image_caption="Microsoft Ignite 2026 — Agent 365 Business Analytics & AI FinOps",
        speaker_notes="Ask how many shadow AI subscriptions are on corporate cards today. Emphasize Agent 365 covers BOTH Microsoft and non-Microsoft AI.",
        accent_color=C_BLUE,
    )

    add_interactive_slide(
        prs, 10, total_pages,
        section_label="Microsoft Frontier Right Now (3 of 6)",
        title="Project Perception — Autonomous Cyber Defense",
        question_tag="Break or Breach · Security Debate",
        question_text="With autonomous attacks under 3 hours and 60+ local AI agents on developer laptops, can a human-only SOC keep up—or do we need Guardian Agents?",
        bullets=[
            "Red · Blue · Green team: Continuous attack simulation, triage & auto-hardening",
            "Agentic insider discovery: Inventories 60+ local agents (Copilot, Claude Code, Codex)",
            "Human Playbooks: Leaders set policy & delegation; Guardian Agents execute",
            "Unified with Agent 365: Shared agent registry, Defender & Purview signals",
        ],
        image_filename="perception_diagram.png",
        image_caption="Microsoft Security · Project Perception & Guardian Agents (Oct 2026)",
        speaker_notes="Tie directly back to Slide 3 (Break or Breach). Ask Security leads if they know how many local coding agents are running on corporate laptops today.",
        accent_color=C_RED_SOFT,
    )

    add_interactive_slide(
        prs, 11, total_pages,
        section_label="Microsoft Frontier Right Now (4 of 6)",
        title="GitHub Copilot Fusion & Multi-Agent Code Review",
        question_tag="No Right Answer · Engineering Debate",
        question_text="When an 8-agent multi-model reviewer catches bugs faster than manual PR queues, should we shrink human review boards—or risk silent AI tech debt?",
        bullets=[
            "Copilot Fusion (Oct 2026): Auto-routes & critiques models (~50% cost, 40% faster)",
            "Multi-Agent Review (Nov 30, 2026): Lite (4×), Balanced (3×), Max (8× ensemble)",
            "Repo Skills & MCP: Enforces team standards & pulls Jira/ADO context into PRs",
            "Tested in Stream C today: Compare Gemini 4 Neon vs latest Claude Opus live",
        ],
        image_filename="official_copilot_fusion.png",
        image_caption="GitHub Blog (2026) — GitHub Copilot Fusion Model Routing & Orchestration",
        speaker_notes="Highlight that GitHub's multi-agent review post dropped Nov 30, 2026! Ask engineering leads what a senior engineer's primary job becomes now.",
        accent_color=C_PURPLE,
    )

    add_interactive_slide(
        prs, 12, total_pages,
        section_label="Microsoft Frontier Right Now (5 of 6)",
        title="Azure SRE Agent — 24/7 AI Reliability Teammate",
        question_tag="Ops Autonomy · Discussion",
        question_text="At 2:00 AM during a major production outage, which actions should an Azure SRE Agent run autonomously—and where must it wake up an on-call human?",
        bullets=[
            "Microsoft Customer Zero: 11,000+ agents · 100+ min → 4 min remediation",
            "Native Teams teammate: Own Entra Agent ID; @mention directly in war rooms",
            "Cross-team A2A protocol: App & Network SRE agents collaborate across RBAC",
            "Multi-cloud ready: Connects Azure, AWS, GCP, Grafana, GitHub & ADO",
        ],
        image_filename="official_sre_agent_teams.png",
        image_caption="Microsoft Ignite 2026 — Azure SRE Agent in Microsoft Teams",
        speaker_notes="Poll Infra/Ops leads on the 2 AM autonomy ladder: read-only RCA? restart container? rollback? firewall change?",
        accent_color=C_BLUE,
    )

    add_interactive_slide(
        prs, 13, total_pages,
        section_label=f"Microsoft Frontier Right Now (6 of 6)  ·  Deep Dive Lead: {co_speaker}",
        title="Agentic Loop (a.k.a. Threadlight) — Pilot to Production",
        question_tag="No Right Answer · Delivery Debate",
        question_text="Roughly 80% of enterprise AI pilots stall after demo day. Is the bottleneck picking the right LLM—or engineering discipline around specs, evals & runtime controls?",
        bullets=[
            "Spec-driven skills: Guides Copilot from business process → Foundry Hosted Agent",
            "Reflective Agentic Loop: Production traces → rubrics → Agent Optimizer diffs",
            "Production-grade Day 1: Entra Agent ID, telemetry, rollback & Agent 365 built in",
            f"Full 50-min Deep Dive at 11:40: Live walkthrough led by {co_speaker}",
        ],
        image_filename="threadlight_workspace.png",
        image_caption="Threadlight / Agentic Loop — Governed Foundry Agent Delivery Workspace",
        speaker_notes=f"Close the 30-min Opening & Frontier Conversation here, break for 30 minutes (10:30–11:00), and tee up Fabric IQ (11:00) followed by {co_speaker}'s dedicated 50-minute Agentic Loop (Threadlight) deep dive at 11:40!",
        accent_color=C_TEAL,
    )

    # =========================================================================
    # SLIDE 14: ALL 3 HANDS-ON STREAMS OVERVIEW (FABRIC IQ · FOUNDRY IQ · GITHUB VS CLAUDE)
    # =========================================================================
    s14 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_bg(s14)
    add_rect(s14, 0, 0, 13.333, 0.07, C_BLUE, rounded=False)
    add_textbox(s14, 0.55, 0.26, 9.0, 0.28, "LIVE DEEP DIVES & HANDS-ON HACKATHON  ·  ALL 3 STREAMS", font_size=10, color=C_BLUE, bold=True, font_name=FONT_TITLE)
    add_textbox(s14, 0.55, 0.52, 12.2, 0.55, "Three Hands-On Streams — Pick One or Build All Three", font_size=26, color=C_TEXT, bold=True, font_name=FONT_TITLE)

    streams = [
        (
            "STREAM A · 11:00 (40m)",
            "Microsoft Fabric IQ",
            C_TEAL,
            lead_speaker,
            "official_fabric_iq_framework.png",
            [
                "Workspace, Lakehouse & Eventhouse",
                "7-entity Ontology & 4-hop Graph GQL",
                "Fabric Data Agent + Operations Agent",
            ],
        ),
        (
            "STREAM B · 13:30 (45m) *",
            "Microsoft Foundry IQ",
            C_PURPLE,
            lead_speaker,
            "foundry_agent_service.png",
            [
                "Zero-key Foundry + AI Search SOP KB",
                "Fabric IQ + Foundry IQ federation",
                "Multi-Agent Supervisor + Red-Team Evals",
            ],
        ),
        (
            "HANDS-ON LABS · STREAM C · 14:15 *",
            "GitHub Copilot vs Claude",
            C_ORANGE,
            f"{lead_speaker} & {co_speaker}",
            "stream_c_overview.png",
            [
                "Copilot App & VS Code · Neon vs Opus",
                "Work IQ, Draw.io, Learn & PPTX MCPs",
                "5-Slide Team Deck + Fabric Excel App",
            ],
        ),
    ]

    col_w = 3.88
    gap = 0.295
    for idx, (tag, head, acc, spk, img_file, b_list) in enumerate(streams):
        cx = 0.55 + idx * (col_w + gap)
        add_rect(s14, cx, 1.25, col_w, 5.58, C_WHITE, border_color=C_BORDER, border_pt=1.0, rounded=True)
        add_rect(s14, cx, 1.25, col_w, 0.08, acc, rounded=False)
        add_textbox(s14, cx + 0.18, 1.42, col_w - 0.36, 0.26, f"{tag}  ·  {spk}", 9.5, acc, True, FONT_TITLE)
        add_textbox(s14, cx + 0.18, 1.68, col_w - 0.36, 0.38, head, 17, C_TEXT, True, FONT_TITLE)
        add_fitted_image(s14, ASSETS_DIR / img_file, cx + 0.18, 2.15, col_w - 0.36, 2.18)
        add_bullet_box(s14, cx + 0.16, 4.46, col_w - 0.32, 2.25, b_list, font_size=12.5)

    add_footer(s14, 14, total_pages)
    set_notes(s14, (
        "THREE-STREAM OVERVIEW: Highlight that every attendee has full instructions and starter code for ALL THREE streams in the GitHub repo—plus "
        f"{co_speaker}'s dedicated 55-minute Agentic Loop (Threadlight) deep dive at 11:45!"
    ))

    # =========================================================================
    # SLIDE 15: HANDS-ON LAUNCH & GITHUB GOLDEN TICKET QR CODE
    # =========================================================================
    s15 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_bg(s15)
    add_rect(s15, 0, 0, 13.333, 0.07, C_BLUE, rounded=False)
    add_textbox(s15, 0.55, 0.26, 9.0, 0.28, "HANDS-ON LABS  ·  GET STARTED", font_size=10, color=C_BLUE, bold=True, font_name=FONT_TITLE)
    add_textbox(s15, 0.55, 0.52, 12.2, 0.55, "Your Workshop Kit Is Live — Let’s Build", font_size=26, color=C_TEXT, bold=True, font_name=FONT_TITLE)

    # Closing question callout
    add_rect(s15, 0.55, 1.18, 12.23, 0.96, C_BLUE_TINT, border_color=C_BORDER, border_pt=0.75)
    add_rect(s15, 0.55, 1.18, 0.09, 0.96, C_BLUE, rounded=False)
    add_textbox(
        s15, 0.80, 1.26, 11.75, 0.80,
        "Closing Question:  “Which ONE workflow should we take from today's immersion to a governed 60-day pilot?”",
        font_size=16, color=C_TEXT, bold=True, font_name=FONT_TITLE, anchor=MSO_ANCHOR.MIDDLE
    )

    step_cards = [
        (
            "STEP 1 · COPILOT LICENSE",
            "Redeem GitHub Golden Ticket",
            C_BLUE,
            [
                "Scan QR code below (or open Presenter link)",
                "Sign in with GitHub to activate Copilot",
                "Open GitHub Copilot App or VS Code",
            ] if golden_ticket_url else [
                "Open your facilitator's Golden Ticket link",
                "Activate your workshop Copilot license",
                "Open GitHub Copilot App or VS Code",
            ],
        ),
        (
            "STEP 2 · REPO & TENANT",
            "Clone & Sign In",
            C_TEAL,
            [
                "Repo: github.com/threadkeeper/ai-immersion-session",
                "Sign in via InPrivate to app.fabric.microsoft.com & ai.azure.com",
                "Use your assigned attendee card credentials",
            ],
        ),
        (
            "STEP 3 · CHOOSE STREAM",
            "Build Across A, B or C",
            C_PURPLE,
            [
                "Stream A: stream-a-fabric-iq/ (Ontology & Agents)",
                "Stream B: stream-b-foundry-iq/ (SOP KB & Multi-Agent)",
                "Stream C: stream-c-copilot-vs-claude/ (5-Slide Deck & Fabric App)",
            ],
        ),
    ]

    for idx, (k, h, acc, blist) in enumerate(step_cards):
        cx = 0.55 + idx * (col_w + gap)
        add_rect(s15, cx, 2.38, col_w, 4.45, C_WHITE, border_color=C_BORDER, border_pt=1.0, rounded=True)
        add_rect(s15, cx, 2.38, col_w, 0.07, acc, rounded=False)
        add_textbox(s15, cx + 0.18, 2.56, col_w - 0.36, 0.26, k, 9.5, acc, True, FONT_TITLE)
        h_box = add_textbox(s15, cx + 0.18, 2.84, col_w - 0.36, 0.38, h, 16, C_TEXT, True, FONT_TITLE)
        if idx == 0 and golden_ticket_url:
            h_box.text_frame.paragraphs[0].runs[0].hyperlink.address = golden_ticket_url
            add_bullet_box(s15, cx + 0.16, 3.28, col_w - 0.32, 1.55, blist, font_size=12)
            try:
                import qrcode
                qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=2)
                qr.add_data(golden_ticket_url)
                qr.make(fit=True)
                img = qr.make_image(fill_color="#242424", back_color="#FFFFFF")
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                buf.seek(0)
                s15.shapes.add_picture(buf, Inches(cx + 0.99), Inches(4.78), width=Inches(1.90), height=Inches(1.90))
            except ImportError:
                add_textbox(s15, cx + 0.20, 5.20, col_w - 0.40, 0.50, "(Install qrcode[pil] for QR)", 10, C_MUTED)
        else:
            add_bullet_box(s15, cx + 0.16, 3.34, col_w - 0.32, 3.30, blist, font_size=13)

    add_footer(s15, 15, total_pages)
    notes_extra = f"\n\nPRIVATE GOLDEN TICKET LINK (DO NOT POST PUBLICLY): {golden_ticket_url}" if golden_ticket_url else ""
    set_notes(s15, (
        "WRAP-UP: Distribute attendee cards, display the QR code, and capture the top 1–2 workflows for a 60-day pilot."
        + notes_extra
    ))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    print(f"Generated {len(prs.slides)}-slide corporate Microsoft interactive deck -> {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build interactive corporate Microsoft AI Immersion PowerPoint deck")
    parser.add_argument("--golden-ticket-url", default="", help="Optional private GitHub Golden Ticket URL (embedded with QR code on Slide 15; local gitignored PPTX only)")
    parser.add_argument("--lead-speaker", default="Lead Facilitator", help="Primary speaker name for local facilitator deck")
    parser.add_argument("--co-speaker", default="Co-Facilitator", help="Co-facilitator name for Agentic Loop / Threadlight & Stream C")
    parser.add_argument("--opening-partner", default="Opening Partner", help="Co-presenter for Opening & Frontier Conversation")
    parser.add_argument("--output", default=str(Path(__file__).resolve().parent / "Contoso-Pharma-AI-Immersion-Frontier-Session.pptx"))
    args = parser.parse_args()
    build_presentation(
        Path(args.output),
        golden_ticket_url=args.golden_ticket_url,
        lead_speaker=args.lead_speaker,
        co_speaker=args.co_speaker,
        opening_partner=args.opening_partner,
    )
