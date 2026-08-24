import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_presentation():
    prs = Presentation()
    # 16:9 Widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Theme Palette
    COLOR_BG = RGBColor(15, 23, 42)        # Slate-900
    COLOR_CARD = RGBColor(30, 41, 59)      # Slate-800
    COLOR_ACCENT = RGBColor(56, 189, 248)   # Sky-400
    COLOR_AMBER = RGBColor(251, 191, 36)   # Amber-400
    COLOR_GREEN = RGBColor(52, 211, 153)   # Emerald-400
    COLOR_TEXT = RGBColor(241, 245, 249)    # Slate-100
    COLOR_MUTED = RGBColor(148, 163, 184)   # Slate-400

    def add_slide_bg(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = COLOR_BG
        bg.line.fill.background()
        return bg

    def add_header(slide, title_text, category_text="NO WRONG DOOR · BRITE SPARK 2026"):
        # Header category
        tx_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.4))
        tf = tx_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = category_text.upper()
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = COLOR_ACCENT

        # Title
        tx_box2 = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.7), Inches(0.8))
        tf2 = tx_box2.text_frame
        tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = title_text
        p2.font.size = Pt(26)
        p2.font.bold = True
        p2.font.color.rgb = COLOR_TEXT

    # -------------------------------------------------------------------------
    # SLIDE 1: Title Slide
    # -------------------------------------------------------------------------
    slide1 = prs.slides.add_slide(blank_layout)
    add_slide_bg(slide1)

    # Accent decorative box
    box1 = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.5), Inches(1.5), Inches(10.333), Inches(4.5))
    box1.fill.solid()
    box1.fill.fore_color.rgb = COLOR_CARD
    box1.line.color.rgb = COLOR_ACCENT

    tf = box1.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "NO WRONG DOOR"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = COLOR_ACCENT
    p.alignment = PP_ALIGN.CENTER

    p2 = tf.add_paragraph()
    p2.text = "Autonomous Resilient Resident Integration Platform"
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = COLOR_TEXT
    p2.alignment = PP_ALIGN.CENTER

    p3 = tf.add_paragraph()
    p3.text = "\n\"One resident. One view. Even when systems fail.\""
    p3.font.size = Pt(18)
    p3.font.italic = True
    p3.font.color.rgb = COLOR_AMBER
    p3.alignment = PP_ALIGN.CENTER

    p4 = tf.add_paragraph()
    p4.text = "\n\nBrite Spark 2026 Hackathon  |  Day 2 Challenge Upgrade (40% Unreliable Source)"
    p4.font.size = Pt(13)
    p4.font.color.rgb = COLOR_MUTED
    p4.alignment = PP_ALIGN.CENTER

    # -------------------------------------------------------------------------
    # SLIDE 2: Problem Statement & Day 2 Challenge
    # -------------------------------------------------------------------------
    slide2 = prs.slides.add_slide(blank_layout)
    add_slide_bg(slide2)
    add_header(slide2, "The Problem & Day 2 Surprise Challenge")

    # Left Card: Problem
    c1 = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0))
    c1.fill.solid()
    c1.fill.fore_color.rgb = COLOR_CARD
    c1.line.color.rgb = COLOR_MUTED
    tf1 = c1.text_frame
    tf1.word_wrap = True

    p = tf1.paragraphs[0]
    p.text = "🏛 The Core Problem"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = COLOR_AMBER

    bullets1 = [
        "Disconnected Legacy Systems: Government case workers navigate isolated portals with conflicting data formats (JSON REST vs Legacy XML).",
        "Duplicate Paginated Records: Resident Index occasionally duplicates records across REST pages (canonical ID vs page duplicates).",
        "Slow Legacy Response Times: Benefits Register XML service introduces ~1.5s delay per query.",
        "Operational Inefficiency: High risk of false conclusions and duplicated manual effort."
    ]
    for b in bullets1:
        p_b = tf1.add_paragraph()
        p_b.text = "• " + b
        p_b.font.size = Pt(13)
        p_b.font.color.rgb = COLOR_TEXT

    # Right Card: Day 2 Surprise
    c2 = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(1.8), Inches(5.6), Inches(5.0))
    c2.fill.solid()
    c2.fill.fore_color.rgb = COLOR_CARD
    c2.line.color.rgb = COLOR_AMBER
    tf2 = c2.text_frame
    tf2.word_wrap = True

    p = tf2.paragraphs[0]
    p.text = "⚡ Day 2 Surprise Challenge"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = COLOR_AMBER

    bullets2 = [
        "Permanent 40% Failure Rate: Benefits Register XML service permanently fails ~40% of HTTP requests (python3 services/xml_service.py --port 8082 --failure-rate 0.40).",
        "Mandatory Requirement: Service failure rate MUST NOT be reduced or patched at source.",
        "Autonomous System Goal: Transform system to autonomously handle fetch -> retry -> coalesce -> circuit breaker -> cache -> graceful degradation -> recovery."
    ]
    for b in bullets2:
        p_b = tf2.add_paragraph()
        p_b.text = "• " + b
        p_b.font.size = Pt(13)
        p_b.font.color.rgb = COLOR_TEXT

    # -------------------------------------------------------------------------
    # SLIDE 3: System Architecture
    # -------------------------------------------------------------------------
    slide3 = prs.slides.add_slide(blank_layout)
    add_slide_bg(slide3)
    add_header(slide3, "Layered Architecture & Decoupled Adapters")

    arch_boxes = [
        ("1. Presentation Layer", "React 18 + TypeScript Dashboard (Port 5173)\nLive Telemetry & Resilience Lab Control Drawer", COLOR_ACCENT, Inches(0.8), Inches(1.8)),
        ("2. Unified Integration API", "FastAPI Orchestration Backend (Port 8000)\nDeduplication, Identity Resolution & Data Quality Engine", COLOR_GREEN, Inches(0.8), Inches(3.1)),
        ("3. Resilience Pipeline", "Request Coalescer (Singleflight) | Bounded Retries (Max 3)\nIndependent Circuit Breakers | Smart TTL Cache (Fresh/Stale)", COLOR_AMBER, Inches(0.8), Inches(4.4)),
        ("4. Legacy Source Adapters", "Resident Index REST Adapter (Port 8081)\nBenefits Register XML Adapter (Port 8082 - 40% Fail Rate)", COLOR_MUTED, Inches(0.8), Inches(5.7))
    ]

    for title, desc, color, x, y in arch_boxes:
        box = slide3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(11.7), Inches(1.0))
        box.fill.solid()
        box.fill.fore_color.rgb = COLOR_CARD
        box.line.color.rgb = color
        tf = box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = color
        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(12)
        p2.font.color.rgb = COLOR_TEXT

    # -------------------------------------------------------------------------
    # SLIDE 4: Singleflight Request Coalescing
    # -------------------------------------------------------------------------
    slide4 = prs.slides.add_slide(blank_layout)
    add_slide_bg(slide4)
    add_header(slide4, "Singleflight Request Coalescing (Day 2 Innovation)")

    # Big Card
    c = slide4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    c.fill.solid()
    c.fill.fore_color.rgb = COLOR_CARD
    c.line.color.rgb = COLOR_ACCENT
    tf = c.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "🔀 Preventing Upstream Retry Storms"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = COLOR_ACCENT

    items = [
        "The Problem: Under a 40% failure rate, multiple concurrent client requests for the same resident (e.g. Maria Delgado) would generate redundant HTTP calls, magnifying upstream load and triggering exponential retry storms.",
        "The Solution (Singleflight Pattern): RequestCoalescer intercepts duplicate in-flight requests using asyncio.Future objects.",
        "Leader Execution: The first request registers as the 'Leader' and initiates the actual HTTP request to Benefits Register.",
        "Follower Coalescing: Subsequent concurrent requests for the exact same resident register as 'Followers' and await the Leader's Future.",
        "Shared Result Distribution: When the Leader finishes, the result is broadcast to all 5 waiting callers simultaneously, executing ONLY 1 upstream call!"
    ]
    for it in items:
        p_i = tf.add_paragraph()
        p_i.text = "• " + it
        p_i.font.size = Pt(14)
        p_i.font.color.rgb = COLOR_TEXT

    # -------------------------------------------------------------------------
    # SLIDE 5: Multi-Layer Resilience Defense
    # -------------------------------------------------------------------------
    slide5 = prs.slides.add_slide(blank_layout)
    add_slide_bg(slide5)
    add_header(slide5, "6-Layer Autonomous Defense Pipeline")

    layers = [
        ("Layer 1: Smart TTL Cache", "Serves Fresh cache (0-5m) instantly. If Stale (5-30m), serves data & triggers background refresh.", Inches(0.8), Inches(1.8)),
        ("Layer 2: Singleflight Coalescing", "Merges concurrent in-flight requests into 1 single upstream HTTP call.", Inches(6.7), Inches(1.8)),
        ("Layer 3: Circuit Breaker", "CLOSED -> OPEN -> HALF-OPEN state machine. Trips on 3 consecutive failures to protect downstream.", Inches(0.8), Inches(3.6)),
        ("Layer 4: Bounded Retries", "Max 3 attempts with exponential backoff & randomized jitter. Per-attempt timeout strictly 3.0s.", Inches(6.7), Inches(3.6)),
        ("Layer 5: Safe Identity Resolution", "Sets identity_match to 'unavailable' when source is down (never makes false identity claims).", Inches(0.8), Inches(5.4)),
        ("Layer 6: Graceful Degradation", "Returns HTTP 200 with resident details populated and benefits: null instead of total API failure.", Inches(6.7), Inches(5.4))
    ]

    for title, desc, x, y in layers:
        box = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.8), Inches(1.5))
        box.fill.solid()
        box.fill.fore_color.rgb = COLOR_CARD
        box.line.color.rgb = COLOR_GREEN
        tf = box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = COLOR_GREEN
        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(12)
        p2.font.color.rgb = COLOR_TEXT

    # -------------------------------------------------------------------------
    # SLIDE 6: Identity Matching Engine
    # -------------------------------------------------------------------------
    slide6 = prs.slides.add_slide(blank_layout)
    add_slide_bg(slide6)
    add_header(slide6, "Probabilistic Weighted Identity Matching")

    c = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    c.fill.solid()
    c.fill.fore_color.rgb = COLOR_CARD
    c.line.color.rgb = COLOR_AMBER
    tf = c.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "🧠 Weighted Similarity Formula (No Common Foreign Keys)"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = COLOR_AMBER

    p_eq = tf.add_paragraph()
    p_eq.text = "Confidence Score = (Name * 0.40) + (DOB * 0.30) + (Address * 0.20) + (City * 0.10)"
    p_eq.font.size = Pt(16)
    p_eq.font.bold = True
    p_eq.font.color.rgb = COLOR_ACCENT

    details = [
        "Text Normalization Pipeline: Standardizes address abbreviations (Ave -> avenue, St -> street, Rd -> road) and token reordering (LAST, First -> First LAST).",
        ">= 0.90 (AUTO MATCH): High confidence match. Automatically merged into unified resident record.",
        "0.70 - 0.89 (POSSIBLE MATCH): Moderate confidence match. Merged with explicit amber UI indicator.",
        "< 0.70 (DO NOT MERGE): Low confidence. Records remain separate to prevent corrupting resident history.",
        "Source Offline (UNAVAILABLE): Set to status: 'unavailable' with reason 'benefits_source_unavailable'."
    ]
    for d in details:
        p_d = tf.add_paragraph()
        p_d.text = "• " + d
        p_d.font.size = Pt(13)
        p_d.font.color.rgb = COLOR_TEXT

    # -------------------------------------------------------------------------
    # SLIDE 7: Explicit Degradation Policy Matrix
    # -------------------------------------------------------------------------
    slide7 = prs.slides.add_slide(blank_layout)
    add_slide_bg(slide7)
    add_header(slide7, "Explicit Degradation & Zero False Claims Matrix")

    table_shape = slide7.shapes.add_table(5, 5, Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    table = table_shape.table

    headers = ["Scenario", "HTTP Status", "Resident Data", "Benefits Data", "UI Status Badge"]
    for i, h in enumerate(headers):
        cell = table.cell(0, i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_CARD
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.bold = True
        p.font.size = Pt(13)
        p.font.color.rgb = COLOR_ACCENT

    rows = [
        ("Both Sources Healthy", "HTTP 200", "✅ Complete", "✅ Complete", "HIGH CONFIDENCE (97%)"),
        ("Benefits 40% Fail (No Cache)", "HTTP 200", "✅ Complete", "❌ null", "PARTIAL DATA (40% FAIL)"),
        ("Benefits 40% Fail (Stale Cache)", "HTTP 200", "✅ Complete", "⚠️ Stale Data", "STALE DATA (Bg Refresh)"),
        ("Circuit Breaker OPEN", "HTTP 200", "✅ Complete", "⚠️ Stale / null", "CIRCUIT BREAKER OPEN")
    ]
    for row_idx, r in enumerate(rows, start=1):
        for col_idx, val in enumerate(r):
            cell = table.cell(row_idx, col_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_CARD
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(12)
            p.font.color.rgb = COLOR_TEXT

    # -------------------------------------------------------------------------
    # SLIDE 8: Verification & Automated Test Suite
    # -------------------------------------------------------------------------
    slide8 = prs.slides.add_slide(blank_layout)
    add_slide_bg(slide8)
    add_header(slide8, "Verification & Automated Test Suite (100% Pass)")

    c = slide8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    c.fill.solid()
    c.fill.fore_color.rgb = COLOR_CARD
    c.line.color.rgb = COLOR_GREEN
    tf = c.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "🧪 11/11 Automated Pytest Suite Passing"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = COLOR_GREEN

    test_bullets = [
        "test_singleflight_request_coalescing: Verified 5 concurrent requests execute 1 upstream call.",
        "test_graceful_degradation_when_benefits_register_fails: Verified HTTP 200 partial response.",
        "test_circuit_breaker_transitions: Verified CLOSED -> OPEN -> HALF-OPEN state changes.",
        "test_parse_xml_single_record & test_parse_xml_records_list: Verified XML element parsing.",
        "test_deduplicate_residents: Verified deduplication across paginated REST records.",
        "test_identity_matching (exact, possible, no_match): Verified weighted matching tiers.",
        "Frontend Production Bundle: tsc && vite build compiled in 5.81s with 0 errors."
    ]
    for tb in test_bullets:
        p_tb = tf.add_paragraph()
        p_tb.text = "✓ " + tb
        p_tb.font.size = Pt(13)
        p_tb.font.color.rgb = COLOR_TEXT

    # -------------------------------------------------------------------------
    # SLIDE 9: Master One-Command Launcher & Demo Script
    # -------------------------------------------------------------------------
    slide9 = prs.slides.add_slide(blank_layout)
    add_slide_bg(slide9)
    add_header(slide9, "One-Command Master Launcher & Judge Demo Script")

    c = slide9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    c.fill.solid()
    c.fill.fore_color.rgb = COLOR_CARD
    c.line.color.rgb = COLOR_ACCENT
    tf = c.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "🚀 Master Launch Command"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = COLOR_ACCENT

    p_cmd = tf.add_paragraph()
    p_cmd.text = "py run_all.py  (or  .\\run.ps1  /  ./run.sh)"
    p_cmd.font.size = Pt(16)
    p_cmd.font.bold = True
    p_cmd.font.color.rgb = COLOR_AMBER

    demo_steps = [
        "Step 1: Open http://localhost:5173 in browser.",
        "Step 2: Click 'Maria Delgado' to view unified profile and 97% high confidence identity score.",
        "Step 3: Click 'Why do we know this?' to demonstrate Explainable Data Lineage.",
        "Step 4: Execute consecutive queries under 40% failure mode to see automatic retries, stale cache fallback, and graceful degradation.",
        "Step 5: Click 'Demo 2: Test 5x Concurrent Request Coalescing' and view request trace proving 5 queries coalesced into 1 upstream call!"
    ]
    for ds in demo_steps:
        p_ds = tf.add_paragraph()
        p_ds.text = "• " + ds
        p_ds.font.size = Pt(13)
        p_ds.font.color.rgb = COLOR_TEXT

    # Save presentation
    output_path = os.path.join(ROOT_DIR, "No_Wrong_Door_Presentation.pptx")
    prs.save(output_path)
    print(f"Presentation saved successfully to: {output_path}")
    return output_path

if __name__ == "__main__":
    create_presentation()
