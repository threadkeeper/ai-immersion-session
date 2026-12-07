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
- Covers the 60-minute Frontier Conversation, all 5 live tech demos
  (Project Perception, Fabric IQ, Agent Builder & Cowork, Agentic Loop /
  Threadlight, Foundry IQ), and closes with the upcoming Azure GenAI Hackathon.
- Generated *.pptx files and downloaded assets/ are gitignored so private
  speaker names, Golden Ticket QR links, and local media stay strictly local.

Usage:
    # Generic public build:
    python presentations/build_deck.py

    # Facilitator build with speaker names (stays local & gitignored):
    python presentations/build_deck.py \
        --opening-partner "Opening Partner" \
        --lead-speaker "Lead Facilitator" \
        --security-speaker "Security Specialist" \
        --copilot-speaker "Copilot Specialist" \
        --co-speaker "Co-Facilitator" \
        --hackathon-date "February 2027"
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

# Modern Microsoft Azure Website Palette (Clean, Understated, Editorial)
C_WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
C_CANVAS     = RGBColor(0xFF, 0xFF, 0xFF)
C_SURFACE    = RGBColor(0xF5, 0xF7, 0xFA)  # Modern Azure soft light surface
C_SURFACE_2  = RGBColor(0xEE, 0xF2, 0xF7)  # Secondary light cool surface
C_BLUE       = RGBColor(0x00, 0x78, 0xD4)  # Microsoft Azure Blue
C_BLUE_DARK  = RGBColor(0x00, 0x5A, 0x9E)  # Deep Azure Blue
C_NAVY       = RGBColor(0x00, 0x28, 0x55)  # Midnight Azure Navy
C_BLUE_TINT  = RGBColor(0xEE, 0xF4, 0xFB)  # Subtle Azure callout wash
C_TEAL       = RGBColor(0x00, 0x82, 0x72)  # Fabric / Operations accent
C_TEAL_TINT  = RGBColor(0xEE, 0xF9, 0xF4)  # Subtle green/teal wash
C_PURPLE     = RGBColor(0x5C, 0x2D, 0x91)  # Foundry / AI accent
C_ORANGE     = RGBColor(0xCA, 0x50, 0x10)  # Subtle warm highlight
C_RED_SOFT   = RGBColor(0xA4, 0x26, 0x2C)  # Understated Microsoft alert red
C_RED_TINT   = RGBColor(0xFD, 0xE7, 0xE9)
C_TEXT       = RGBColor(0x0F, 0x17, 0x2A)  # Deep slate-navy ink
C_TEXT_BODY  = RGBColor(0x33, 0x41, 0x55)  # Crisp dark slate body
C_MUTED      = RGBColor(0x47, 0x55, 0x69)  # Muted slate captions/footers
C_SUBTLE     = RGBColor(0x64, 0x74, 0x8B)  # Secondary footnote ink
C_BORDER     = RGBColor(0xD8, 0xE0, 0xEB)  # Hairline Azure divider

FONT_TITLE = "Segoe UI Semibold"
FONT_BODY  = "Segoe UI"

ASSETS_DIR = Path(__file__).resolve().parent / "assets"

NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"


def _strip_shadow(shape) -> None:
    """Remove PowerPoint default shape drop shadows for a crisp flat editorial look."""
    shape.shadow.inherit = False
    spPr = shape._element.find(f"{{{NS_P}}}spPr")
    if spPr is not None:
        for old in spPr.findall(f"{{{NS_A}}}effectLst"):
            spPr.remove(old)
        etree.SubElement(spPr, f"{{{NS_A}}}effectLst")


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
    _strip_shadow(sh)
    return sh


def _add_rich_runs(p, text: str, font_size: float, color, base_bold=False, bold_color=C_TEXT) -> None:
    """Render inline **bold** and *italic* segments cleanly inside a PowerPoint paragraph."""
    import re
    tokens = re.split(r"(\*\*.*?\*\*|\*[^*]+?\*)", text)
    for tok in tokens:
        if not tok:
            continue
        is_b = base_bold
        is_i = False
        content = tok
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            is_b = True
            content = tok[2:-2]
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            is_i = True
            content = tok[1:-1]
        # Handle nested **bold** inside *italic* cleanly
        if is_i and "**" in content:
            subparts = content.split("**")
            for sidx, sub in enumerate(subparts):
                if not sub:
                    continue
                sb = (sidx % 2 == 1) or base_bold
                r = p.add_run()
                r.text = sub
                r.font.name = FONT_TITLE if sb else FONT_BODY
                r.font.size = Pt(font_size)
                r.font.bold = sb
                r.font.italic = True
                r.font.color.rgb = bold_color if sb else C_MUTED
            continue
        r = p.add_run()
        r.text = content
        r.font.name = FONT_TITLE if is_b else FONT_BODY
        r.font.size = Pt(font_size)
        r.font.bold = is_b
        r.font.italic = is_i
        r.font.color.rgb = bold_color if is_b else (C_MUTED if is_i else color)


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
    if "*" in text:
        _add_rich_runs(p, text, font_size, color, base_bold=bold, bold_color=C_TEXT if not bold else color)
    else:
        r = p.add_run()
        r.text = text
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_bullet_box(slide, left, top, width, height, bullets: list[str], font_size=15, color=C_TEXT_BODY,
                   space_after=11, line_spacing=1.18, bullet_color=C_BLUE):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)

    for idx, item in enumerate(bullets):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        r_dot = p.add_run()
        r_dot.text = "•  "
        r_dot.font.name = FONT_TITLE
        r_dot.font.size = Pt(font_size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = bullet_color

        if "**" in item:
            _add_rich_runs(p, item, font_size, color)
        elif ":" in item:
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
        "Microsoft AI Immersion Session  |  Interactive Frontier",
        font_size=9.5, color=C_MUTED
    )
    add_textbox(
        slide, 11.4, 7.12, 1.38, 0.28,
        f"{page_num} / {total_pages}",
        font_size=9.5, color=C_MUTED, align=PP_ALIGN.RIGHT
    )


def add_fitted_image(slide, img_path: Path, box_left: float, box_top: float, box_w: float, box_h: float, caption: str = ""):
    """Embed an editorial ink-trace visual seamlessly inside a clean white hairline frame."""
    shapes = []
    frame = add_rect(slide, box_left, box_top, box_w, box_h, C_WHITE, border_color=C_BORDER, border_pt=0.75, rounded=False)
    shapes.append(frame)

    pad = 0.14
    cap_h = 0.34 if caption else 0.0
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
        cap_rule = add_rect(slide, box_left + 0.22, box_top + box_h - 0.38, box_w - 0.44, 0.012, C_BORDER, rounded=False)
        cap = add_textbox(
            slide, box_left + 0.14, box_top + box_h - 0.33, box_w - 0.28, 0.26,
            caption, font_size=9.2, color=C_SUBTLE, align=PP_ALIGN.CENTER
        )
        shapes.extend([cap_rule, cap])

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
    question_text: str,
    solution_label: str,
    bullets: list[str],
    image_filename: str,
    image_caption: str,
    speaker_notes: str,
) -> None:
    """
    Uniform modern Microsoft Azure editorial discussion slide (Problem-First -> Solution Reveal):
    - Consistent white canvas, Azure Blue (#0078D4) hairline top bar & kickers,
      Midnight Navy (#0F172A) titles, hairline borders, zero drop shadows.
    - Always visible on entry: Problem Theme Kicker + Problem/Challenge Heading + Leadership Question.
    - Revealed on Click #1: Microsoft Solution Header + Key Takeaways (left) + Editorial Ink-Trace Visual (right).
    """
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_bg(slide)

    # Uniform top accent bar across entire deck
    add_rect(slide, 0, 0, 13.333, 0.06, C_BLUE, rounded=False)

    # VISIBLE ON ENTRY: Uniform Problem Theme kicker + Problem/Challenge Heading
    add_textbox(slide, 0.55, 0.22, 12.23, 0.26, section_label.upper(), font_size=9.8, color=C_BLUE, bold=True, font_name=FONT_TITLE)
    add_textbox(slide, 0.55, 0.46, 12.23, 0.50, title, font_size=24.5, color=C_TEXT, bold=True, font_name=FONT_TITLE)

    # VISIBLE ON ENTRY: Uniform clean Question callout (soft Azure wash, uniform Azure bar)
    add_rect(slide, 0.55, 1.14, 12.23, 1.28, C_BLUE_TINT, border_color=C_BORDER, border_pt=0.75, rounded=False)
    add_rect(slide, 0.55, 1.14, 0.07, 1.28, C_BLUE, rounded=False)
    add_textbox(
        slide, 0.82, 1.18, 11.73, 1.20,
        f"“{question_text}”",
        font_size=16.5, color=C_TEXT, bold=True, font_name=FONT_TITLE, anchor=MSO_ANCHOR.MIDDLE
    )

    # REVEALED ON CLICK #1: Microsoft Solution Card (Left) + Seamless Editorial Ink-Trace Visual (Right)
    reveal_shapes = []

    bullet_card = add_rect(slide, 0.55, 2.64, 5.75, 4.18, C_WHITE, border_color=C_BORDER, border_pt=0.75, rounded=False)
    bullet_bar = add_rect(slide, 0.55, 2.64, 5.75, 0.05, C_NAVY, rounded=False)
    bullet_hdr = add_textbox(slide, 0.78, 2.79, 5.30, 0.28, solution_label.upper(), font_size=8.8, color=C_BLUE_DARK, bold=True, font_name=FONT_TITLE)
    bullet_rule = add_rect(slide, 0.78, 3.10, 5.28, 0.012, C_BORDER, rounded=False)
    bullet_box = add_bullet_box(slide, 0.76, 3.22, 5.35, 3.48, bullets, font_size=13.5, space_after=9, line_spacing=1.16, bullet_color=C_BLUE)
    reveal_shapes.extend([bullet_card, bullet_bar, bullet_hdr, bullet_rule, bullet_box])

    img_path = ASSETS_DIR / image_filename if image_filename else None
    pic_shapes = add_fitted_image(slide, img_path, 6.55, 2.64, 6.23, 4.18, caption=image_caption)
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
    security_speaker: str = "Security Specialist",
    copilot_speaker: str = "Copilot Specialist",
    hackathon_date: str = "February 2027",
) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    total_pages = 17

    # =========================================================================
    # SLIDE 1: CLEAN CORPORATE MICROSOFT TITLE SLIDE (UNIFORM 0.06" TOP BAR)
    # =========================================================================
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_bg(s1)
    add_rect(s1, 0, 0, 13.333, 0.06, C_BLUE, rounded=False)
    add_rect(s1, 8.95, 0.06, 4.383, 7.44, C_SURFACE, rounded=False)
    add_rect(s1, 8.95, 0.06, 0.015, 7.44, C_BORDER, rounded=False)

    add_ms_logo_squares(s1, 0.75, 0.85, size=0.18, gap=0.04)
    add_textbox(s1, 1.28, 0.86, 5.5, 0.36, "Microsoft  |  AI Immersion Session", font_size=14, color=C_MUTED, bold=True, font_name=FONT_TITLE)

    add_textbox(
        s1, 0.75, 1.80, 7.8, 1.8,
        "From “Break or Breach”\nto the Frontier Enterprise",
        font_size=38, color=C_TEXT, bold=True, font_name=FONT_TITLE
    )
    add_textbox(
        s1, 0.75, 3.68, 7.8, 0.95,
        "Cost Management · Governance · Flexibility · Security\nExecutive Challenge-First Dialogue · 5 Live Tech Demos · Commercial Reference",
        font_size=15, color=C_MUTED
    )
    add_rect(s1, 0.75, 5.05, 7.65, 0.98, C_BLUE_TINT, border_color=C_BORDER, border_pt=0.75)
    add_rect(s1, 0.75, 5.05, 0.07, 0.98, C_BLUE, rounded=False)
    add_textbox(
        s1, 1.0, 5.18, 7.20, 0.72,
        "Format Rule: Every slide starts with a real IT leadership challenge.\nDebate first — click to reveal how Microsoft solves it.",
        font_size=13.5, color=C_TEXT, bold=True, font_name=FONT_TITLE, anchor=MSO_ANCHOR.MIDDLE
    )

    # Right column clean visual summary (synced with Slide 2)
    add_textbox(s1, 9.25, 0.78, 3.85, 0.34, "TODAY'S SESSION (10:00 – 15:00)", font_size=11, color=C_BLUE, bold=True, font_name=FONT_TITLE)
    overview_bullets = [
        "**Opening & Frontier Convo (60m):** Challenge-First Dialogue & One-Sheets",
        "**Session A · Agent 365 Control Plane (30m):** Governance & Perception",
        "**Session B · Fabric IQ (30m):** Ontology, Graph & Agents",
        "**Session C · AI Flex Plan & Agent 365 FinOps (30m):** Caps, ROI & Cowork",
        "**Session D · Threadlight & Citadel (30m):** Token Limits to Prod",
        "**Session E · Foundry IQ (30m):** SOP KB & Multi-Agent",
    ]
    add_bullet_box(s1, 9.20, 1.24, 3.90, 4.95, overview_bullets, font_size=12, space_after=9, line_spacing=1.15)
    add_textbox(
        s1, 9.25, 6.18, 3.85, 0.65,
        f"Presenters: {opening_partner}, {lead_speaker}, {security_speaker}, {copilot_speaker} & {co_speaker}",
        font_size=10.5, color=C_MUTED, bold=True
    )
    add_footer(s1, 1, total_pages)
    set_notes(s1, (
        "WELCOME (2 min): Establish the interactive ground rule for IT & Group Tech leadership immediately. "
        "This is built for budget holders and technology gatekeepers — Cost Management, Governance, Flexibility, and Security come first. "
        "Every discussion slide opens with ONLY the problem/challenge and a leadership question (no product spoilers); pause for debate before clicking to reveal the Microsoft solution and visual. "
        "Close with the 3-page Commercial, Licensing & FY27 Cost Levers Reference (Slides 15–17)."
    ))

    # =========================================================================
    # SLIDE 2: 10:00 – 15:00 AGENDA (60m OPENING + 5 LIVE TECH DEMOS)
    # =========================================================================
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_bg(s2)
    add_rect(s2, 0, 0, 13.333, 0.06, C_BLUE, rounded=False)
    add_textbox(s2, 0.55, 0.22, 12.23, 0.26, "SESSION SCHEDULE  ·  10:00 – 15:00 (5 HOURS)", font_size=9.8, color=C_BLUE, bold=True, font_name=FONT_TITLE)
    add_textbox(s2, 0.55, 0.46, 12.23, 0.50, "Agenda — Interactive Conversation & Live Tech Demos", font_size=24.5, color=C_TEXT, bold=True, font_name=FONT_TITLE)

    agenda_rows = [
        ("10:00 – 11:00", "60 min", "Part 1 · Opening & Frontier Conversation (Challenge-First Discussion · Commercial One-Sheets)", f"{opening_partner} & {lead_speaker}", "opening"),
        ("11:00 – 11:30", "30 min", "Morning Break", "All", "break"),
        ("11:30 – 12:00", "30 min", "Session A · Agent 365 Control Plane & Project Perception (Agentic Security)", security_speaker, "demo"),
        ("12:00 – 12:30", "30 min", "Session B · Microsoft Fabric IQ Deep Dive (Ontology, Graph, Data & Ops Agents)", lead_speaker, "demo"),
        ("12:30 – 13:30", "60 min", "Lunch Break", "All", "break"),
        ("13:30 – 14:00", "30 min", "Session C · AI Flex Plan, Agent 365 FinOps & Copilot (Agent Builder / Cowork)", copilot_speaker, "demo"),
        ("14:00 – 14:30", "30 min", "Session D · Agentic Loop (Threadlight) & Citadel — Token Budgets, Throttling & Prod Controls", co_speaker, "demo"),
        ("14:30 – 15:00", "30 min", "Session E · Microsoft Foundry IQ Live Demo (SOP KB, Multi-Agent & Guardrails)", lead_speaker, "demo"),
    ]

    y_pos = 1.12
    add_rect(s2, 0.55, y_pos, 12.23, 0.40, C_NAVY, rounded=False)
    add_textbox(s2, 0.70, y_pos + 0.06, 1.70, 0.28, "TIME", 10.5, C_WHITE, True, FONT_TITLE)
    add_textbox(s2, 2.45, y_pos + 0.06, 1.00, 0.28, "DURATION", 10.5, C_WHITE, True, FONT_TITLE)
    add_textbox(s2, 3.55, y_pos + 0.06, 7.05, 0.28, "SESSION BLOCK", 10.5, C_WHITE, True, FONT_TITLE)
    add_textbox(s2, 10.70, y_pos + 0.06, 1.95, 0.28, "SPEAKER", 10.5, C_WHITE, True, FONT_TITLE)

    for idx, (t_str, dur, topic, spk, kind) in enumerate(agenda_rows):
        ry = y_pos + 0.45 + idx * 0.64
        is_brk = kind == "break"
        row_bg = C_SURFACE if is_brk else (C_BLUE_TINT if kind == "opening" else C_WHITE)
        add_rect(s2, 0.55, ry, 12.23, 0.57, row_bg, border_color=C_BORDER, border_pt=0.75, rounded=False)
        if not is_brk:
            add_rect(s2, 0.55, ry, 0.06, 0.57, C_BLUE, rounded=False)
        txt_col = C_MUTED if is_brk else C_TEXT
        add_textbox(s2, 0.70, ry + 0.13, 1.70, 0.30, t_str, 11.5, C_BLUE_DARK if not is_brk else C_MUTED, True, FONT_TITLE)
        add_textbox(s2, 2.45, ry + 0.13, 1.00, 0.30, dur, 11.5, txt_col, False)
        add_textbox(s2, 3.55, ry + 0.13, 7.05, 0.32, topic, 11.5, txt_col, not is_brk, FONT_TITLE if not is_brk else FONT_BODY)
        add_textbox(s2, 10.70, ry + 0.13, 1.95, 0.30, spk, 11.5, C_BLUE if not is_brk else C_MUTED, not is_brk, FONT_TITLE)

    add_textbox(
        s2, 0.55, 6.72, 12.23, 0.26,
        "Group Tech Lens: Cost Management · Governance · Flexibility · Security — closing with 3-page Commercial, Licensing & FY27 Cost Levers Reference.",
        font_size=10.5, color=C_MUTED
    )
    add_footer(s2, 2, total_pages)
    set_notes(s2, (
        f"AGENDA NOTES: 10:00–11:00 Opening & Frontier Conversation ({opening_partner} & {lead_speaker}), followed by a 30-min Morning Break (11:00–11:30). "
        f"Morning demos: 11:30–12:00 Session A · Agent 365 Control Plane & Project Perception ({security_speaker}) and 12:00–12:30 Session B · Microsoft Fabric IQ ({lead_speaker}). "
        f"12:30–13:30 Lunch Break (60 min). "
        f"Afternoon demos: 13:30–14:00 Session C · AI Flex Plan, Agent 365 FinOps & Copilot Agent Builder/Cowork ({copilot_speaker}), "
        f"14:00–14:30 Session D · Agentic Loop / Threadlight & Citadel token limits/throttling ({co_speaker}), "
        f"and 14:30–15:00 Session E · Microsoft Foundry IQ ({lead_speaker}). "
        f"Note: hands-on build labs remain available in the repo for a follow-up Azure GenAI Hackathon ({hackathon_date})."
    ))

    # =========================================================================
    # SLIDE 3: SECURITY & PATCH VELOCITY (PROBLEM-FIRST -> BREAK OR BREACH REALITY)
    # =========================================================================
    add_interactive_slide(
        prs, 3, total_pages,
        section_label=f"Security & Patch Velocity  ·  {opening_partner} & {lead_speaker}",
        title="Defending at Machine Speed: The “Break or Breach” Dilemma",
        question_text="A critical security flaw hits SAP and core production tonight, and AI attackers can exploit it in under 3 hours. Do you patch right away and risk breaking production, or wait for change control and risk a breach?",
        solution_label="The 2026 Threat Reality  ·  Why Autonomous Defense Matters",
        bullets=[
            "**300% more security flaws:** Over **17,000 CVEs** in 2026 alone—a quarter of every flaw ever recorded",
            "**30 days down to <3 hours:** Automated attacks now exploit new flaws faster than human change windows can meet",
            "**Off-the-shelf attack bots:** Open-source offensive frameworks (**12,000+ forks**) chain weaknesses automatically",
            "**The IT reality:** Manual tickets cannot outrun machine-speed threats—defense has to move at the same speed",
        ],
        image_filename="v4_03_break_or_breach.png",
        image_caption="CrowdStrike CEO George Kurtz (Nov 24, 2026): CVE Velocity & Patch Compression",
        speaker_notes=(
            "Pause on the question first! Ask Infra & Security leadership what their current production & SAP patch window is today before clicking to reveal the CrowdStrike Nov 24, 2026 stats. "
            f"Tee up {security_speaker}'s Session A (11:30) showing how Microsoft extends existing Sentinel & Defender investments rather than adding disconnected tools."
        ),
    )

    # =========================================================================
    # SLIDE 4: PRODUCTION OUTAGE TRIAGE (PROBLEM-FIRST -> AZURE SRE AGENT 1/2)
    # =========================================================================
    add_interactive_slide(
        prs, 4, total_pages,
        section_label="Production Outage Triage  ·  Core Infrastructure & SLAs",
        title="Resolving Complex Cloud & Kubernetes Outages Faster",
        question_text="A complex Kubernetes app goes down and the engineering team is stuck. How can AI help trace the exact cause and get production back up?",
        solution_label="Microsoft Solution  ·  Azure SRE Agent (Telemetry + Git RCA)",
        bullets=[
            "**Reads live logs automatically:** **Azure SRE Agent** checks **AKS pod logs, App Insights & Log Analytics** in minutes to isolate what failed",
            "**Traces to the exact line of code:** Connects to **GitHub / Azure DevOps** to match the live error directly to the **exact file and line**",
            "**Names the change & owner:** Points straight to the **commit, PR, and developer** behind the break—cutting hours of war-room guesswork",
            "**Proposes the fix under human control:** Posts a **draft fix / rollback PR** in **Teams**—nothing ships without human approval",
        ],
        image_filename="v4_04_sre_k8s_rca.png",
        image_caption="Azure SRE Agent — Telemetry-to-Commit Root Cause Analysis & Guarded Remediation",
        speaker_notes=(
            "Let Infra/Ops & Architecture leads answer first without giving away the product! Click Next to reveal Azure SRE Agent (GA since March 2026; Teams teammate, Entra Agent ID, A2A, AWS/GCP/Grafana connectors in public preview): "
            "it reads live AKS/Log Analytics telemetry AND connected GitHub/ADO repos to trace an outage down to the exact breaking line, "
            "the developer commit that introduced it, and a proposed PR fix—while keeping humans in control of merge/deploy via Entra RBAC. "
            "Proof points (Ignite Nov 2026): Microsoft internal 11,000+ agents cutting 100+ min remediation to 4 min; external customer Ecolab finding root causes 60% faster and reclaiming 3–4 hours per incident. "
            "Cost note: $0.10/AAU ($0.40/hr always-on ≈ $292/mo; 30-day always-on waiver for new customers) + variable token AAUs with a hard monthly cap (500–1,000,000 AAU)."
        ),
    )

    # =========================================================================
    # SLIDE 5: WORKPLACE DATA BOUNDARIES (PROBLEM-FIRST -> WORK IQ & PURVIEW)
    # =========================================================================
    add_interactive_slide(
        prs, 5, total_pages,
        section_label="Workplace Data Boundaries  ·  Governance & Licensing",
        title="Preventing Data Oversharing Across Workplace AI",
        question_text="If we turn on AI across company emails, chats, and files tomorrow, how do we stop a junior employee from accidentally surfacing board papers or HR files?",
        solution_label="Microsoft Solution  ·  Work IQ, Entra ID & Purview DLP",
        bullets=[
            "**Only sees what the user can see:** **Work IQ** mirrors your existing **Entra ID & Purview** access rules—no hidden privilege creep",
            "**Blocks sensitive & external traps:** **Purview DLP & sensitivity labels** stop restricted files and untrusted external emails from feeding AI",
            "**Stays inside your M365 perimeter:** Reads **Teams, Outlook & SharePoint** in place—no copying company data into third-party clouds",
            "**Clean license split:** Everyday M365 AI sits inside **per-user seats (Copilot / E7)**; custom app calls meter via **Copilot Credits**",
        ],
        image_filename="v4_05_work_iq.png",
        image_caption="Microsoft Work IQ — Delegated Entra ID, Purview DLP & Clear USL/Credit Boundary",
        speaker_notes=(
            "Focus on gatekeeper confidence before clicking: Purview sensitivity labels, oversharing controls, and P1/E5/E7 licensing prerequisites. "
            "On reveal, explain how Work IQ keeps data inside M365 with zero privilege creep and separates USL vs. custom Work IQ API Copilot Credits."
        ),
    )

    # =========================================================================
    # SLIDE 6: ENTERPRISE DATA FRAGMENTATION (PROBLEM-FIRST -> FABRIC IQ)
    # =========================================================================
    add_interactive_slide(
        prs, 6, total_pages,
        section_label="Enterprise Data Fragmentation  ·  Architecture & Truth",
        title="Unifying Operational Truth Across Siloed Enterprise Systems",
        question_text="Our operational data sits across SAP, ServiceNow, Veeva, and older SQL databases that don’t always match. What happens if teams plug AI straight into those silos—and how do we build one trusted source first?",
        solution_label="Microsoft Solution  ·  Fabric IQ & Ontology  (Session B · 12:00)",
        bullets=[
            "**One trusted data foundation:** **Microsoft Fabric IQ** brings **SAP, ServiceNow, Veeva & SQL** together under one governed **OneLake** layer",
            "**Define business terms once:** Shared **Ontology** maps core concepts (**Sites, Batches, Shipments, SLAs**) so every team gets the same answer",
            "**Exact answers, not AI guesses:** **Graph queries** follow real relationships step-by-step instead of letting an AI guess across tables",
            "**Predictable capacity spend:** Runs on existing **Fabric Capacity (F-SKU)**—no separate per-user AI add-on for every report or alert",
        ],
        image_filename="v4_06_fabric_iq.png",
        image_caption="Microsoft Fabric IQ — Unified OneLake Ontology, Graph GQL, Data & Ops Agents",
        speaker_notes=f"Ask Enterprise Architecture & Data leads how they prevent fragmented AI data pipelines across SAP, ServiceNow, Veeva, and SQL. Click to reveal Fabric IQ and preview Session B (12:00) with {lead_speaker}.",
    )

    # =========================================================================
    # SLIDE 7: REGULATED AI COMPLIANCE (PROBLEM-FIRST -> FOUNDRY IQ)
    # =========================================================================
    add_interactive_slide(
        prs, 7, total_pages,
        section_label="Regulated AI Compliance  ·  Production Sign-Off Gates",
        title="Enforcing Safety & Audit Checks Before Deploying AI on SOPs",
        question_text="A team is ready to deploy an AI agent that scans SOPs in real time to flag issues. What mandatory safety checks must IT enforce before allowing it into production?",
        solution_label="Microsoft Solution  ·  Foundry IQ & AI Search  (Session E · 14:30)",
        bullets=[
            "**Mandatory source proof:** **Foundry IQ & Azure AI Search** link every finding straight back to the exact approved SOP document",
            "**No shared passwords or open endpoints:** Enforces **Entra ID sign-in, private networking & prompt-attack shields** before go-live",
            "**Human sign-off & instant kill-switch:** High-risk findings require a named reviewer—and IT can pause or turn off any agent immediately",
            "**Clear project billing:** Runs on **Azure PAYG / PTU** or pooled **AI Flex Plan** with full spend tracking per project",
        ],
        image_filename="v4_07_foundry_iq.png",
        image_caption="Microsoft Foundry IQ — Governed Agentic Retrieval, Shields & Human Sign-Off",
        speaker_notes=f"Push on IT's production sign-off checklist for regulated workflows before clicking. Click to reveal Foundry IQ and preview Session E (14:30) with {lead_speaker}.",
    )

    # =========================================================================
    # SLIDE 8: EXTERNAL DATA & SHADOW AI (PROBLEM-FIRST -> WEB IQ VIA MCP)
    # =========================================================================
    add_interactive_slide(
        prs, 8, total_pages,
        section_label="External Data & Shadow AI  ·  Security Perimeter",
        title="Blending Live External Web Info Without Data Leaks",
        question_text="Staff are already pasting company info into public AI websites for quick answers. How do we let internal AI check live web updates—like regulatory alerts or supplier delays—without leaking company data?",
        solution_label="Microsoft Solution  ·  Web IQ via MCP & Global Secure Access",
        bullets=[
            "**Approved web door only:** **Microsoft Web IQ** pulls live external updates (**regulatory notices, CVEs, port delays**) through an **allowlisted MCP gate**",
            "**Stops shadow AI leaks:** **Global Secure Access & DLP** block confidential data from leaving to consumer AI sites",
            "**Live clickable sources:** Every external fact comes with a live URL—never outdated AI training memory",
            "**One security boundary:** Keeps internal data and approved web signals governed under the same Microsoft security rules",
        ],
        image_filename="v4_08_web_iq.png",
        image_caption="Microsoft Web IQ — Allowlisted MCP Egress, Global Secure Access & Shadow AI Blocking",
        speaker_notes="Ask Security & Network leads where they draw the line between blanket blocking (which drives shadow AI) vs. allowlisted MCP egress inspected by Global Secure Access.",
    )

    # =========================================================================
    # SLIDE 9: AUTONOMOUS AGENT IDENTITY (PROBLEM-FIRST -> COPILOT AUTOPILOT & ENTRA AGENT ID)
    # =========================================================================
    add_interactive_slide(
        prs, 9, total_pages,
        section_label="Autonomous Agent Identity  ·  IAM & Lifecycle Governance",
        title="Governing Autonomous Agents Like Digital Employees",
        question_text="A department wants to give an AI assistant its own email and calendar to chase updates automatically. How do we control what it can do, who owns it, and what happens when that person leaves?",
        solution_label="Microsoft Solution  ·  Copilot Autopilot, Entra Agent ID & MXC",
        bullets=[
            "**Named human owner:** Every **Copilot Autopilot** agent gets an **Entra Agent ID** tied to a sponsor—auto-flagged if that person leaves",
            "**Locked cloud sandbox:** Runs in an isolated workspace (**MXC**) strictly limited to what its owner is already allowed to access",
            "**Asks before acting:** Pings its owner 1:1 in **Teams** before sending external emails, sharing files, or deleting anything",
            "**Clear metered cost:** Requires owner's **Copilot / E7 seat** + **100 Copilot Credits/agent/mo** baseline + actual usage",
        ],
        image_filename="v4_09_autopilot.png",
        image_caption="Microsoft Copilot Autopilot — Entra Agent ID, MXC Sandbox & 1:1 Teams Approval Gate",
        speaker_notes=(
            "Ask IAM & Security leads how they handle orphan bots when an owner leaves. Click to reveal Copilot Autopilot + Entra Agent ID + MXC "
            "(clarify: cloud digital teammate, not Windows Autopilot imaging) with transparent metered Copilot Credits."
        ),
    )

    # =========================================================================
    # SLIDE 10: AI FINOPS & BUDGET CONTROL (PROBLEM-FIRST -> AI FLEX PLAN & AGENT 365 FINOPS)
    # =========================================================================
    add_interactive_slide(
        prs, 10, total_pages,
        section_label="AI FinOps & Budget Control  ·  Hard Caps & ROI",
        title="Setting Hard AI Spend Caps, Flexible Budgets & Proving ROI",
        question_text="The CFO asks what the group is spending on AI and whether it is worth it. How do we set hard budget limits per team, move budget between projects, and cut unused licenses?",
        solution_label="Microsoft Solution  ·  AI Flex & Agent 365 FinOps  (Session C · 13:30)",
        bullets=[
            "**Hard team & user caps:** **Agent 365 FinOps** sets strict monthly spend limits per team or project with automatic warning alerts",
            "**One flexible AI budget:** **AI Flex Plan** pools one 1- or 3-year commitment so you shift budget freely across **Copilot, Foundry, GitHub & Security**",
            "**Spot shelfware fast:** Tracks **hours saved, dollar ROI, active vs. unused seats & error rates** across Microsoft and 3rd-party AI",
            "**Built for IT + Finance:** Read-only Finance dashboards give full budget visibility without touching admin settings (**Session C · 13:30**)",
        ],
        image_filename="v4_10_agent365_finops.png",
        image_caption="Microsoft Agent 365 Business Analytics & AI Flex Plan — Pooled Caps & ROI Visibility",
        speaker_notes=(
            f"Core budget-holder slide! Debate hard caps & shelfware first, then click to reveal AI Flex Plan + Agent 365 FinOps (default 4,000 Copilot Credit/user/mo guardrail, read-only FinOps views). "
            f"Tee up {copilot_speaker}'s Session C live demo at 13:30."
        ),
    )

    # =========================================================================
    # SLIDE 11: CLOUD COST DRIFT (PROBLEM-FIRST -> AZURE COST % ALERTS & SRE AGENT 2/2)
    # =========================================================================
    add_interactive_slide(
        prs, 11, total_pages,
        section_label="Cloud Cost Drift & Observability  ·  Automated FinOps Ops",
        title="Detecting & Stopping Silent Cloud Bill Creep",
        question_text="The cloud bill has been climbing by $20 every day for a month, yet nobody deployed anything new in 30 days. How do we find out why and stop it from happening again?",
        solution_label="Microsoft Solution  ·  Azure Cost % Alerts & Azure SRE Agent",
        bullets=[
            "**Catch drift early with % alerts:** Turn on **Azure Cost Management percentage-per-resource alerts** so quiet daily creep fires in days, not at month-end",
            "**AI finds the exact culprit:** **Azure SRE Agent** confirms zero new deployments and traces the **+$20/day** jump to one specific resource",
            "**Root cause uncovered:** Pinpoints a **Log Analytics workspace** growing unchecked because **no data retention (TTL) policy** was ever set",
            "**Fix + permanent guardrail:** Applies a **30-day retention/TTL rule + low-cost log tier** and blocks future workspaces created without TTL",
        ],
        image_filename="v4_11_sre_cost_ttl.png",
        image_caption="Azure Cost % Alerts + Azure SRE Agent — Isolating Unbounded Log Analytics TTL Drift",
        speaker_notes=(
            "Pause and let Infra & FinOps leaders walk through how long a silent +$20/day (+$600/month) drift normally hides inside an enterprise bill! "
            "Click to reveal the two-part Microsoft solution: (1) proactive % per-resource alerts catch drift early, and "
            "(2) Azure SRE Agent pinpoints the Log Analytics workspace missing a TTL policy and proposes both the 30-day retention fix and an Azure Policy guardrail."
        ),
    )

    # =========================================================================
    # SLIDE 12: AGENT SPRAWL & SOC CAPACITY (PROBLEM-FIRST -> AGENT 365 CONTROL PLANE & PERCEPTION)
    # =========================================================================
    add_interactive_slide(
        prs, 12, total_pages,
        section_label="Agent Sprawl & SOC Capacity  ·  Multi-Vendor Security",
        title="Controlling Multi-Vendor Agent Sprawl & Scaling SOC Output",
        question_text="AI agents are popping up inside SAP, ServiceNow, Veeva, Microsoft 365, and on staff laptops—while our security team is already stretched thin. How do we see and control every agent in one place without buying disconnected tools?",
        solution_label="Microsoft Solution  ·  Agent 365 & Perception  (Session A · 11:30)",
        bullets=[
            "**One register for every agent:** **Agent 365 Control Plane** discovers & governs **Microsoft, SAP, ServiceNow, Veeva & rogue laptop bots** in one view",
            "**Builds on your Sentinel & Defender:** **Project Perception** plugs straight into your existing security stack—clearing alert noise so analysts focus on real risks",
            "**Continuous test, triage & harden:** **Red · Blue · Green** agents test weaknesses and propose fixes inside **Human Playbooks** you approve",
            f"**Session A live demo (11:30):** **{security_speaker}** walks through **Agent 365 Control Plane & Project Perception** right after break",
        ],
        image_filename="v4_12_perception_gov.png",
        image_caption="Microsoft Agent 365 Control Plane & Project Perception — Extending Sentinel & Defender",
        speaker_notes=(
            "Tie directly back to Slide 3 (Break or Breach) and existing Sentinel investments: stress this is NOT selling disconnected security tools, "
            "it is governing multi-vendor agent sprawl (SAP, Veeva, ServiceNow, rogue local bots) and scaling SOC analyst output on top of Defender/Sentinel. "
            f"Tee up {security_speaker}'s Session A demo at 11:30."
        ),
    )

    # =========================================================================
    # SLIDE 13: MULTI-MODEL CONSOLIDATION (PROBLEM-FIRST -> GITHUB COPILOT FUSION)
    # =========================================================================
    add_interactive_slide(
        prs, 13, total_pages,
        section_label="Multi-Model & Vendor Consolidation  ·  Procurement & Policy",
        title="Consolidating Multi-Model AI Demand & Cutting Spend",
        question_text="Teams are putting separate ChatGPT, Claude, and Gemini subscriptions on corporate cards. How do we give everyone the top AI models under one secure contract while cutting total spend?",
        solution_label="Microsoft Solution  ·  GitHub Copilot Fusion & Enterprise Governance",
        bullets=[
            "**One contract, all top models:** **GitHub Copilot** gives teams **OpenAI, Claude & Gemini** under enterprise **IP protection, SSO & central policy**",
            "**Smart routing cuts spend ~50%:** **Copilot Fusion** sends routine tasks to fast, cheaper models and saves heavy models for hard problems (**40% faster**)",
            "**Replaces corporate-card shadow AI:** IT controls approved models, coding standards & data connectors from one admin screen",
            "**Simple, predictable pricing:** **$0 seat** with GitHub Enterprise Cloud (metered), or **$19 Biz / $39 Ent** (1,900 / 3,900 pooled AI credits)—overage eligible for **AI Flex Plan & MACC**",
        ],
        image_filename="v4_13_copilot_fusion.png",
        image_caption="GitHub Copilot Fusion — One Governed Contract Across OpenAI, Claude & Gemini",
        speaker_notes=(
            "Frame strictly for CIO / Procurement / Enterprise Architecture before clicking: instead of signing separate contracts for Anthropic, OpenAI, and Google, "
            "click to reveal GitHub Copilot Fusion consolidating models under one enterprise contract while cutting routing/token spend ~50%."
        ),
    )

    # =========================================================================
    # SLIDE 14: API & TOKEN GOVERNANCE (PROBLEM-FIRST -> THREADLIGHT & CITADEL)
    # =========================================================================
    add_interactive_slide(
        prs, 14, total_pages,
        section_label="API & Token Governance  ·  Production Runtime Controls",
        title="Managing Individual Project Token Budgets and Throttling",
        question_text="A business unit launches an AI app that gets stuck in a loop overnight and burns the group’s monthly AI budget by morning. How do we enforce hard token caps, throttling, and instant shut-offs per project?",
        solution_label="Microsoft Solution  ·  Threadlight & Citadel  (Session D · 14:00)",
        bullets=[
            "**Hard per-project caps & throttling:** **Citadel (Azure APIM Gateway)** automatically slows down traffic spikes (**429**) and blocks spend at quota (**403**)",
            "**Shared capacity with team chargeback:** Pools reserved AI capacity (**PTU**) centrally and tracks exact token spend per business unit",
            "**Safe release & $0 open-source pattern:** **Threadlight** (*$0 licence fee*) runs on **Foundry Hosted Agents (GA)** with automated evals & one-click rollback",
            f"**Session D live demo (14:00):** **{co_speaker}** demonstrates **Threadlight & Citadel** token budgets & throttling live",
        ],
        image_filename="v4_14_threadlight_citadel.png",
        image_caption="Threadlight Agentic Loop & Citadel AI Gateway — Token Budgets, Throttling & Rollback",
        speaker_notes=(
            f"Ask Architecture & Infra leads how they stop a single runaway API loop from burning the monthly token budget. Click to reveal Threadlight (Microsoft GBB open-source pattern, $0 license fee, running on Foundry Hosted Agents GA; some optimizer steps in preview—verify demo subscription allow-list!) + Citadel (Azure APIM AI Gateway). "
            f"Note on governance & cost: Hosted agents get basic Entra identity/tracing out of the box; premium Agent 365 governance requires Agent 365 ($15 pupm) or E7 ($99 pupm). Foundry usage draws down MACC and fits under AI Flex Plan. "
            f"Transition cleanly into our 3-page Commercial, Licensing & FY27 Cost Levers Reference (Slides 15–17) and tee up {co_speaker}'s Session D at 14:00."
        ),
    )

    # =========================================================================
    # SLIDE 15: COMMERCIAL ONE-SHEET (1 OF 3) — AI FLEX PLAN VS. UBB
    # =========================================================================
    s15 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_bg(s15)
    add_rect(s15, 0, 0, 13.333, 0.06, C_BLUE, rounded=False)
    add_textbox(s15, 0.55, 0.22, 12.23, 0.26, "COMMERCIAL REFERENCE  ·  ONE-SHEET 1 OF 3", font_size=9.8, color=C_BLUE, bold=True, font_name=FONT_TITLE)
    add_textbox(s15, 0.55, 0.46, 12.23, 0.50, "AI Commercial Model — AI Flex Plan vs. Usage-Based Billing (UBB)", font_size=24.5, color=C_TEXT, bold=True, font_name=FONT_TITLE)

    col_l_x, col_r_x, col_w = 0.55, 6.78, 6.00
    card_y, card_h = 1.12, 4.74

    # LEFT COLUMN: AI FLEX PLAN
    add_rect(s15, col_l_x, card_y, col_w, card_h, C_BLUE_TINT, border_color=C_BORDER, border_pt=0.75, rounded=False)
    add_rect(s15, col_l_x, card_y, col_w, 0.06, C_BLUE, rounded=False)
    add_textbox(s15, col_l_x + 0.22, card_y + 0.16, col_w - 0.44, 0.24, "POOLED AI COMMITMENT  ·  MCA-E ONLY [1][2]", 9.2, C_BLUE_DARK, True, FONT_TITLE)
    add_textbox(s15, col_l_x + 0.22, card_y + 0.40, col_w - 0.44, 0.36, "Covered by Microsoft AI Flex Plan", 17, C_NAVY, True, FONT_TITLE)
    add_textbox(
        s15, col_l_x + 0.22, card_y + 0.78, col_w - 0.44, 0.44,
        "**Single 1-yr or 3-yr monetary commitment** (upfront or monthly; **MCA-E** via account team) funding eligible AI tokens & credits from one balance:",
        11.2, C_TEXT_BODY
    )
    add_rect(s15, col_l_x + 0.22, card_y + 1.28, col_w - 0.44, 0.015, C_BORDER, rounded=False)
    flex_bullets = [
        "**Microsoft Foundry Tokens:** Model inference (**PAYG & PTU**, incl. **Claude CCUs** via Marketplace at **100% MACC**) [2][5]",
        "**Copilot Credits (Shared Pool):** **Copilot Studio** agents, **Cowork**, **Autopilot**, **Work IQ API** & UBB frontier models [1][2]",
        "**GitHub AI Consumption:** Metered **GitHub AI Credits** beyond included seats (MACC-eligible when billed on Azure) [2]",
        "**Security AI Consumption:** **Security Copilot** compute & **Microsoft Perception** agentic SOC consumption [2][3]",
        "**Key Terms to Know:** Shift one budget dynamically across teams; **unused balance forfeited at term end** *(no cancel/exchange; EA uses P3)* [1]",
    ]
    add_bullet_box(s15, col_l_x + 0.18, card_y + 1.40, col_w - 0.36, 3.22, flex_bullets, font_size=11.8, space_after=8, line_spacing=1.15, bullet_color=C_BLUE)

    # RIGHT COLUMN: UBB (PAYG), RESERVATIONS & FIXED USL SEATS
    add_rect(s15, col_r_x, card_y, col_w, card_h, C_WHITE, border_color=C_BORDER, border_pt=0.75, rounded=False)
    add_rect(s15, col_r_x, card_y, col_w, 0.06, C_NAVY, rounded=False)
    add_textbox(s15, col_r_x + 0.22, card_y + 0.16, col_w - 0.44, 0.24, "METERED PAYG, INFRASTRUCTURE & FIXED SEATS [1][4][6]", 9.2, C_NAVY, True, FONT_TITLE)
    add_textbox(s15, col_r_x + 0.22, card_y + 0.40, col_w - 0.44, 0.36, "Covered by UBB (PAYG), F-SKU & Fixed USL", 17, C_TEXT, True, FONT_TITLE)
    add_textbox(
        s15, col_r_x + 0.22, card_y + 0.78, col_w - 0.44, 0.44,
        "**Usage-Based Billing (UBB)** bills pay-as-you-go via Azure (zero upfront commit), alongside **Azure infra**, **Fabric capacity** & **per-user seats**:",
        11.2, C_TEXT_BODY
    )
    add_rect(s15, col_r_x + 0.22, card_y + 1.28, col_w - 0.44, 0.015, C_BORDER, rounded=False)
    ubb_bullets = [
        "**UBB Copilot Credits (PAYG):** **$0.01 / credit** via Azure sub *(MACC-eligible; packs rise **$200 → $250/mo** on 1 Jan 2027 = same $0.01/cr)* [1]",
        "**Azure SRE Agent (UBB AAU):** **$0.10 / AAU** — **$0.40/hr** always-on *(~$292/mo; 30-day waiver)* + token AAUs with monthly cap (**500–1M AAU**) [4]",
        "**Citadel & Foundry Infrastructure:** **Azure APIM**, **AI Search**, **Storage**, **Private Endpoints** & **Log Analytics** *(Azure PAYG / MACC)* [5][6]",
        "**Fabric Capacity (F-SKU):** **Fabric IQ** runs on **Fabric F-SKU** *(not in AI Flex Plan; ~**41% off** via 1- or 3-yr Fabric reservation)*",
        "**Fixed Per-User Seats (USL):** **M365 E5, M365 Copilot, Agent 365, M365 E7 & GitHub** remain annual **per-user licences** [1]",
    ]
    add_bullet_box(s15, col_r_x + 0.18, card_y + 1.40, col_w - 0.36, 3.22, ubb_bullets, font_size=11.8, space_after=8, line_spacing=1.15, bullet_color=C_NAVY)

    # Uniform Bottom Decision Strip
    add_rect(s15, 0.55, 6.00, 12.23, 0.62, C_SURFACE, border_color=C_BORDER, border_pt=0.75, rounded=False)
    add_rect(s15, 0.55, 6.00, 0.07, 0.62, C_BLUE, rounded=False)
    add_textbox(
        s15, 0.78, 6.06, 11.85, 0.50,
        "**Budget Playbook:**  **USL** funds fixed seats & Agent 365  →  **AI Flex Plan** *(MCA-E)* pools AI tokens/credits under MACC  →  **UBB / Reservations** cover burst, SRE, Fabric & core infra.",
        font_size=11.2, color=C_TEXT_BODY, anchor=MSO_ANCHOR.MIDDLE
    )

    add_textbox(
        s15, 0.55, 6.72, 12.23, 0.26,
        "Refs: [1] Learn Flex Plan & Copilot Credit P3 (Nov–Dec 2026)  ·  [2] Copilot Credits Guide (Dec 2026)  ·  [3] Perception GA  ·  [4] Azure SRE Pricing  ·  [5] Foundry & Claude CCU  ·  [6] Azure APIM",
        font_size=8.2, color=C_SUBTLE
    )
    add_footer(s15, 15, total_pages)
    set_notes(s15, (
        "COMMERCIAL ONE-SHEET (1 OF 3) — FLEX VS. UBB TALK TRACK:\n"
        "• Clear mental model for CIO & Finance: USL = fixed everyday seats + Agent 365 control plane; AI Flex Plan (MCA-E only) = single 1- or 3-year pool covering Foundry tokens (incl. Claude CCU), Copilot Credits, GitHub AI, and Security Copilot/Perception; UBB/PAYG = pay-as-you-go overflow/pilots plus Azure infra (APIM/Citadel, AI Search, Networking, Log Analytics, SRE Agent AAUs) and Fabric F-SKU capacity.\n"
        "• Important 1 Jan 2027 commercial note: Copilot Credit P3 and Agent P3 built-in tier discounts (5%–20%) end 1 Jan 2027; from then P3 is EA-only with no renewals or tier discounts, and capacity packs rise from $200 to $250/mo (same $0.01/credit as PAYG, unused credits expire monthly).\n"
        "• Confirm whether the customer's Azure/MACC sits on EA or MCA-E — AI Flex Plan requires MCA-E.\n\n"
        "SOURCES:\n"
        "[1] https://learn.microsoft.com/en-us/azure/cost-management-billing/benefits/flex-plan/flex-plan-overview & https://learn.microsoft.com/en-us/azure/cost-management-billing/reservations/copilot-credit-p3\n"
        "[2] https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/bade/documents/products-and-services/en-us/ai/CopilotCreditsGuide.pdf\n"
        "[3] Microsoft Perception GA (Ignite Nov 2026)\n"
        "[4] https://azure.microsoft.com/en-us/pricing/details/sre-agent/\n"
        "[5] https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-billing\n"
        "[6] https://azure.microsoft.com/en-us/pricing/details/api-management/"
    ))

    # =========================================================================
    # SLIDE 16: LICENSING ONE-SHEET (2 OF 3) — TIERS & INDICATIVE PRICING
    # =========================================================================
    s16 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_bg(s16)
    add_rect(s16, 0, 0, 13.333, 0.06, C_BLUE, rounded=False)
    add_textbox(s16, 0.55, 0.22, 12.23, 0.26, "LICENSING & PRICING REFERENCE  ·  ONE-SHEET 2 OF 3", font_size=9.8, color=C_BLUE, bold=True, font_name=FONT_TITLE)
    add_textbox(s16, 0.55, 0.46, 12.23, 0.50, "License Tiers & Indicative Pricing — Frontier Management & Agentic Stack", font_size=24.5, color=C_TEXT, bold=True, font_name=FONT_TITLE)

    # TOP BAND: 4 Foundational M365 Per-User Tiers (Uniform Azure Navy / Azure Blue / Slate palette)
    tier_cards = [
        ("BASE PREREQUISITE", "Microsoft 365 E5", "$60 /user/mo", "Up from $57 *(Jul 2026)*; required base for standalone **Agent 365** *(or E3 + Sec/Purview)* [1]", C_MUTED, C_WHITE),
        ("EVERYDAY AI USL", "Microsoft 365 Copilot", "$30 /user/mo", "No base SKU req. *(since Dec 2026)*; required for **Cowork & Autopilot** UBB [2]", C_BLUE_DARK, C_WHITE),
        ("CONTROL PLANE ADD-ON", "Agent 365 Standalone", "$15 /user/mo", "Licensed per user *(never per agent)*; basic MSFT insights free, paid unlocks **3rd-party** [1]", C_NAVY, C_WHITE),
        ("ALL-IN FRONTIER BUNDLE", "Microsoft 365 E7", "$99 /user/mo", "**E5 ($60) + Copilot ($30) + Agent 365 ($15) + Entra ($12) = $117** *(+$9 over E5+Copilot)* [1]", C_BLUE, C_BLUE_TINT),
    ]
    tw = 2.94
    tgap = 0.156
    for idx, (kicker, name, price, desc, acc, bg) in enumerate(tier_cards):
        tx = 0.55 + idx * (tw + tgap)
        add_rect(s16, tx, 1.06, tw, 1.30, bg, border_color=C_BORDER, border_pt=0.75, rounded=False)
        add_rect(s16, tx, 1.06, tw, 0.05, acc, rounded=False)
        add_textbox(s16, tx + 0.12, 1.15, tw - 0.24, 0.20, kicker, 8.2, acc, True, FONT_TITLE)
        add_textbox(s16, tx + 0.12, 1.35, tw - 0.24, 0.26, name, 12.2, C_TEXT, True, FONT_TITLE)
        add_textbox(s16, tx + 0.12, 1.60, tw - 0.24, 0.26, price, 13.8, C_NAVY, True, FONT_TITLE)
        add_textbox(s16, tx + 0.12, 1.87, tw - 0.24, 0.46, desc, 8.5, C_TEXT_BODY)

    # MAIN MATRIX: 6 Agentic & Frontier Components
    my = 2.48
    add_rect(s16, 0.55, my, 12.23, 0.34, C_NAVY, rounded=False)
    cols_x = [0.66, 3.30, 6.25, 8.45]
    cols_w = [2.56, 2.86, 2.12, 4.24]
    headers = ["CAPABILITY / PLATFORM", "LICENSE PREREQUISITES", "BILLING MODEL", "INDICATIVE PUBLIC LIST PRICING (USD)"]
    for cx, cw, htxt in zip(cols_x, cols_w, headers):
        add_textbox(s16, cx, my + 0.04, cw, 0.26, htxt, 9.2, C_WHITE, True, FONT_TITLE)

    matrix_rows = [
        (
            "**Agent 365** Control Plane & Business Analytics [1]",
            "**M365 E5** *(or E3 + Defender & Purview)* — or bundled in **E7**",
            "Per-user **USL** *(never per agent)*",
            "**Free** basic MSFT registry/insights · **$15/u/mo** standalone or **$99/u/mo** in **E7** *($90.45 ex-Teams)* for 3rd-party & FinOps",
        ),
        (
            "**Project Perception** *(Microsoft Perception)* [3]",
            "**Defender XDR / Sentinel** + workload Defender / Entra P2 per agent",
            "Consumption (**UBB PAYG** or **AI Flex Plan**)",
            "**Consumption-metered** *(separate from Security Copilot $4/SCU-hr; custom unit schedule via MSFT account team)*",
        ),
        (
            "**Copilot Studio**, Cowork & Autopilot [2][4]",
            "Maker **$0**; **M365 Copilot** req. for Cowork & Autopilot",
            "**Copilot Credits** (**Flex**, **UBB** or EA P3)",
            "**$0.01/cr** PAYG · pack **$200 → $250/mo** *(1 Jan 2027)* · **P3 discounts end 31 Dec 2026** *(Autopilot: 100 cr/agent/mo M365 fee)*",
        ),
        (
            "**Microsoft Foundry** & Threadlight [5]",
            "**Azure Sub** *(Threadlight = **$0** GBB open-source pattern)*",
            "**AI Flex Plan**, **PAYG** *(incl. Claude CCU)* or **PTU**",
            "**PAYG tokens** *(MACC-eligible; **+30% ZA Regional**)* · **1-mo / 1-yr PTU reservations** save 30–70% at steady volume",
        ),
        (
            "**Citadel** *(APIM AI Gateway & Token Limits)* [6]",
            "**Azure API Management** + **Microsoft Foundry**",
            "Azure **PAYG / MACC** (gateway) + **Flex/PAYG**",
            "**APIM:** ~$210/mo *(Basic v2)* · **~$734/mo** *(Std v2)* · **~$3,000/mo** *(Premium/unit)* + model tokens",
        ),
        (
            "**Azure SRE Agent** & **GitHub Copilot** [7][8]",
            "**Azure Sub** (SRE) · **GitHub Enterprise Cloud** (Copilot)",
            "**UBB AAU** (SRE) · **USL + AI Credits** (GitHub)",
            "**SRE:** **$0.40/hr** *(~$292/mo; 30-day waiver)* + capped token AAUs · **GitHub:** **$0** w/ GHEC *(metered)* or **$19 / $39** *(1.9k/3.9k cr)*",
        ),
    ]

    row_h = 0.59
    for idx, (c1, c2, c3, c4) in enumerate(matrix_rows):
        ry = my + 0.36 + idx * (row_h + 0.025)
        rbg = C_WHITE if idx % 2 == 0 else C_SURFACE
        add_rect(s16, 0.55, ry, 12.23, row_h, rbg, border_color=C_BORDER, border_pt=0.6, rounded=False)
        for cx, cw, val in zip(cols_x, cols_w, [c1, c2, c3, c4]):
            add_textbox(s16, cx, ry + 0.04, cw, row_h - 0.08, val, 9.2, C_TEXT_BODY, anchor=MSO_ANCHOR.MIDDLE)

    add_textbox(
        s16, 0.55, 6.62, 12.23, 0.36,
        "Indicative USD public list prices (as of 7 Dec 2026; annual term for USL; ZAR & EA/MCA-E agreement pricing differ). Refs: [1] MSFT Licensing FAQ 122 & E7 Pricing · [2] Copilot Credits Guide (Dec 2026) · [3] Perception GA · [4] Partner Blog (4 Dec 2026) · [5] Foundry & Claude CCU · [6] APIM · [7] SRE Agent · [8] GitHub Docs (Oct 2026)",
        font_size=7.9, color=C_SUBTLE
    )
    add_footer(s16, 16, total_pages)
    set_notes(s16, (
        "LICENSING ONE-SHEET (2 OF 3) — CIO & PROCUREMENT TALK TRACK:\n"
        "• E7 bundle maths ($99 pupm; $90.45 without Teams): E5 ($60 post-Jul 2026) + Copilot ($30) + Agent 365 ($15) + Entra Suite ($12) = $117 à la carte. Against E5 + Copilot ($90), E7 adds BOTH Agent 365 and Entra Suite for just +$9 pupm.\n"
        "• Agent 365 licensing (FAQ 122): Licensed per user — agents are NEVER licensed, no Agent 365 consumption charges yet. Basic MSFT agent registry/insights are free; paid Agent 365 ($15) or E7 ($99) unlocks 3rd-party agents, FinOps Business Analytics, and premium security. Local-agent blocking (e.g. OpenClaw) relies on ME5-level Intune & Defender.\n"
        "• Copilot Credits change (1 Jan 2027): Capacity packs rise $200 -> $250/mo (= $0.01/credit, same as PAYG, unused credits expire monthly), and P3 built-in tier discounts (5%–20%) end 31 Dec 2026.\n"
        "• GitHub Copilot (Oct 28, 2026): Included at $0 seat with GitHub Enterprise Cloud (account-team customers, metered against budgets); Business ($19 / 1,900 pooled credits) & Enterprise ($39 / 3,900) remain available. AI Credits replaced premium requests on 1 Jun 2026.\n"
        "• Foundry regional note: South Africa regional deployments carry a +30% premium vs. Global Standard on newer models and PTUs."
    ))

    # =========================================================================
    # SLIDE 17: FY27 ENTERPRISE COST LEVERS, FUNDED DELIVERY & KEY DATES (3 OF 3)
    # =========================================================================
    s17 = prs.slides.add_slide(prs.slide_layouts[6])
    set_white_bg(s17)
    add_rect(s17, 0, 0, 13.333, 0.06, C_BLUE, rounded=False)
    add_textbox(s17, 0.55, 0.22, 12.23, 0.26, "FY27 COMMERCIAL PLAYBOOK  ·  ONE-SHEET 3 OF 3", font_size=9.8, color=C_BLUE, bold=True, font_name=FONT_TITLE)
    add_textbox(s17, 0.55, 0.46, 12.23, 0.50, "FY27 Enterprise Cost Levers, Funded Delivery & Key Cutoff Dates", font_size=24.5, color=C_TEXT, bold=True, font_name=FONT_TITLE)

    # 3 Uniform Editorial Columns
    c_w = 3.92
    c_gap = 0.235
    c_y, c_h = 1.10, 4.56
    lever_cols = [
        (
            "1. COMMITMENT & BUNDLE LEVERS",
            "Structural Cost Reduction",
            C_NAVY,
            C_WHITE,
            [
                "**MACC + Negotiated ACD:** Draw down one Azure commitment across **Foundry, Claude CCUs (100%), Copilot Credits, GitHub on Azure & AI Flex Plan** *(best rate wins)* [1][2]",
                "**M365 E7 Consolidation:** **$99/u/mo** vs. **$117** à la carte—adds **Agent 365 + Entra Suite** for **+$9** over E5 + Copilot [1]",
                "**Steady-Load Reservations:** **Fabric (~41% off)**, **Foundry PTUs** *(1-mo / 1-yr)*, **Azure Savings Plans** *(up to 65% compute / 35% DB)* & **Reservations** *(up to 72%)* [5]",
            ],
        ),
        (
            "2. FUNDED MICROSOFT DELIVERY",
            "Zero-Cost Enablement & Build",
            C_BLUE,
            C_BLUE_TINT,
            [
                "**FastTrack for M365 (Free):** Remote Microsoft deployment help covering **Copilot & Agent 365** *(150+ eligible seats + ≥1 Copilot seat)* [3]",
                "**FY27 Copilot Voucher Program:** Partner services credit for readiness, data remediation & custom agents *(500+ seats, non-CSP; buy by **30 Jun 2027**)* [3]",
                "**Cloud Accelerate Factory (Free):** Microsoft-led hands-on build for **Agents, Cowork, GitHub & Fabric F-SKU migration** [4]",
                "**Frontier Accelerate:** Cross-cloud architecture expertise, migration funding & **50% off Azure exams** *(Nov 2026)* [4]",
            ],
        ),
        (
            "3. BUILT-IN SPEND GUARDRAILS",
            "Preventing Runaway Bills",
            C_BLUE_DARK,
            C_WHITE,
            [
                "**M365 & Power Platform Caps:** Group/user Copilot Credit spending policies & alerts + **hard per-agent stops** [2]",
                "**Citadel & Foundry Cost Views:** Hard TPM throttling (**429**), monthly token quotas (**403**) & **Foundry fleet cost** visibility [6]",
                "**Azure SRE Agent Cap:** Set a hard monthly ceiling (**500–1,000,000 AAU**) + **30-day always-on waiver** for new customers [7]",
                "**Independent TCO Benchmark:** Microsoft-commissioned **GigaOm study (Dec 2026)** modelled Copilot at lowest TCO vs. ChatGPT & Claude Enterprise [3]",
            ],
        ),
    ]

    for idx, (kicker, head, acc, bg, blist) in enumerate(lever_cols):
        cx = 0.55 + idx * (c_w + c_gap)
        add_rect(s17, cx, c_y, c_w, c_h, bg, border_color=C_BORDER, border_pt=0.75, rounded=False)
        add_rect(s17, cx, c_y, c_w, 0.06, acc, rounded=False)
        add_textbox(s17, cx + 0.18, c_y + 0.16, c_w - 0.36, 0.22, kicker, 8.8, acc, True, FONT_TITLE)
        add_textbox(s17, cx + 0.18, c_y + 0.38, c_w - 0.36, 0.34, head, 15.5, C_TEXT, True, FONT_TITLE)
        add_rect(s17, cx + 0.18, c_y + 0.78, c_w - 0.36, 0.012, C_BORDER, rounded=False)
        add_bullet_box(s17, cx + 0.14, c_y + 0.88, c_w - 0.28, 3.58, blist, font_size=11.0, space_after=7, line_spacing=1.14, bullet_color=acc)

    # BOTTOM TIMELINE STRIP: Critical Commercial Cutoff Dates
    ty, th = 5.80, 0.82
    add_rect(s17, 0.55, ty, 12.23, th, C_SURFACE, border_color=C_BORDER, border_pt=0.75, rounded=False)
    add_rect(s17, 0.55, ty, 0.07, th, C_NAVY, rounded=False)
    add_textbox(s17, 0.76, ty + 0.06, 11.90, 0.22, "COMMERCIAL DATES THAT CHANGE THE MATHS  (DEC 2026 – JUN 2027)", 8.6, C_NAVY, True, FONT_TITLE)

    dates = [
        ("31 Dec 2026", "Last day for Copilot Credit & Agent **P3 tier discounts (5%–20%)**"),
        ("1 Jan 2027", "P3 **EA-only** (no discounts/renewals); Capacity pack **$200 → $250/mo**"),
        ("1 Feb 2027", "Reservation exchanges end for Azure savings-plan services"),
        ("30 Jun 2027", "FY27 ends; **M365 Copilot Voucher** purchase window closes"),
    ]
    dw = 2.94
    for idx, (dt, desc) in enumerate(dates):
        dx = 0.76 + idx * 3.00
        if idx > 0:
            add_rect(s17, dx - 0.10, ty + 0.30, 0.012, 0.44, C_BORDER, rounded=False)
        add_textbox(s17, dx, ty + 0.29, dw, 0.48, f"**{dt}:**  {desc}", 8.7, C_TEXT_BODY)

    add_textbox(
        s17, 0.55, 6.70, 12.23, 0.28,
        "Public FY27 commercial summary (as of 7 Dec 2026). Refs: [1] Learn MACC & E7 · [2] Copilot Credits Guide & P3 (Dec 2026) · [3] FastTrack, KB-01831 & Partner Center (Nov 2026) · [4] Frontier Accelerate & CAF · [5] Azure Savings/Reservations & Fabric · [6] Foundry & APIM · [7] SRE Agent",
        font_size=7.9, color=C_SUBTLE
    )
    add_footer(s17, 17, total_pages)
    notes_extra = f"\n\nPRIVATE GOLDEN TICKET LINK (DO NOT POST PUBLICLY): {golden_ticket_url}" if golden_ticket_url else ""
    set_notes(s17, (
        "FY27 COST LEVERS ONE-SHEET (3 OF 3) — FACILITATOR PRE-MEETING CHECKS (DO NOT PROJECT):\n"
        "• Confirm customer's Azure/MACC agreement type: MCA-E (eligible for AI Flex Plan) vs. EA (falls back to P3; tier discounts end 31 Dec 2026).\n"
        "• Confirm active MACC & current ACD tier before discussing commitment discounting (ACD does not stack with reservations/savings plans — best rate wins).\n"
        "• Confirm ME3 vs. ME5 seat split (standalone Agent 365 requires ME5, or ME3 + Defender Suite + Purview Suite).\n"
        "• Confirm segment eligibility for FY27 M365 Copilot Voucher Program (500+ seats, non-CSP) and FastTrack (150+ seats).\n"
        "• Note annual currency repricing window in Jan 2027 when modelling ZAR vs. USD list prices.\n"
        f"• Optional follow-up: Capture priority workload(s) for a hands-on Azure GenAI Hackathon ({hackathon_date}) using github.com/threadkeeper/ai-immersion-session."
        + notes_extra
    ))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    print(f"Generated {len(prs.slides)}-slide corporate Microsoft interactive deck -> {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build interactive corporate Microsoft AI Immersion PowerPoint deck")
    parser.add_argument("--golden-ticket-url", default="", help="Optional private GitHub Golden Ticket URL (kept in local speaker notes only)")
    parser.add_argument("--opening-partner", default="Opening Partner", help="Co-presenter for Opening & Frontier Conversation")
    parser.add_argument("--lead-speaker", default="Lead Facilitator", help="Primary speaker name for Opening, Fabric IQ & Foundry IQ")
    parser.add_argument("--security-speaker", default="Security Specialist", help="Speaker for Session A · Project Perception")
    parser.add_argument("--copilot-speaker", default="Copilot Specialist", help="Speaker for Session C · Agent Builder & Cowork")
    parser.add_argument("--co-speaker", default="Co-Facilitator", help="Speaker for Session D · Agentic Loop / Threadlight")
    parser.add_argument("--hackathon-date", default="February 2027", help="Target date/month displayed on the closing Azure GenAI Hackathon slide")
    parser.add_argument("--output", default=str(Path(__file__).resolve().parent / "Contoso-Pharma-AI-Immersion-Frontier-Session.pptx"))
    args = parser.parse_args()
    build_presentation(
        Path(args.output),
        golden_ticket_url=args.golden_ticket_url,
        lead_speaker=args.lead_speaker,
        co_speaker=args.co_speaker,
        opening_partner=args.opening_partner,
        security_speaker=args.security_speaker,
        copilot_speaker=args.copilot_speaker,
        hackathon_date=args.hackathon_date,
    )
