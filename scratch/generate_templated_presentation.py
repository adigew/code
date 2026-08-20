import collections
import collections.abc
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

from pptx.oxml.xmlchemy import OxmlElement

def delete_all_slides(prs):
    for i in range(len(prs.slides)-1, -1, -1):
        slide_id = prs.slides._sldIdLst[i].id
        prs.part.drop_rel(prs.slides._sldIdLst[i].rId)
        del prs.slides._sldIdLst[i]

def make_bullet_paragraph(p, level, bullet_char="•"):
    p.level = level
    pPr = p._p.get_or_add_pPr()
    if level == 1:
        pPr.set('marL', '628650')
        pPr.set('indent', '-171450')
    elif level == 2:
        pPr.set('marL', '914400')
        pPr.set('indent', '-171450')
        
    buFont = OxmlElement('a:buFont')
    buFont.set('typeface', 'Arial')
    pPr.append(buFont)
    
    buChar = OxmlElement('a:buChar')
    buChar.set('char', bullet_char)
    pPr.append(buChar)

def set_slide_title(slide, text, title_coords=None):
    if slide.shapes.title:
        title_shape = slide.shapes.title
        title_shape.text = text
        tf = title_shape.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.05)
        tf.margin_bottom = Inches(0.05)
        tf.margin_left = Inches(0.05)
        tf.margin_right = Inches(0.05)
        p = tf.paragraphs[0]
        p.font.name = 'Segoe UI'
        p.font.size = Pt(26) # Compact title
        p.font.bold = True
        
        if title_coords:
            title_shape.left, title_shape.top, title_shape.width, title_shape.height = title_coords

def populate_placeholder(placeholder, items, is_title_slide=False, font_color=None):
    tf = placeholder.text_frame
    tf.word_wrap = True
    tf.text = "" # Clear default text
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.05)
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    
    first = True
    for text, level, bold in items:
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.text = text
        p.level = level
        p.font.name = 'Segoe UI'
        p.font.bold = bold
        
        # Explicit font color if provided
        if font_color:
            p.font.color.rgb = font_color
            
        if is_title_slide:
            if level == 0:
                p.font.size = Pt(22)
                p.space_after = Pt(8)
            else:
                p.font.size = Pt(13)
                p.space_after = Pt(4)
        else:
            if level == 0:
                p.font.size = Pt(13)
                p.space_after = Pt(1)
                p.space_before = Pt(2)
            elif level == 1:
                p.font.size = Pt(10.5)
                p.space_after = Pt(1.5)
            elif level == 2:
                p.font.size = Pt(9)
                p.space_after = Pt(1)

def replace_placeholder_with_image(slide, placeholder_idx, image_path):
    if not os.path.exists(image_path):
        print(f"Warning: Image not found at {image_path}. Keeping text.")
        return False
    
    placeholder = slide.placeholders[placeholder_idx]
    left = placeholder.left
    top = placeholder.top
    width = placeholder.width
    height = placeholder.height
    
    # Remove the placeholder shape
    sp = placeholder.element
    sp.getparent().remove(sp)
    
    # Add picture (let pptx scale height automatically to maintain aspect ratio)
    slide.shapes.add_picture(image_path, left, top + Inches(0.2), width=width)
    return True

def adjust_layout_coords(slide, left_coords, right_coords, title_coords=None):
    for ph in slide.placeholders:
        idx = ph.placeholder_format.idx
        if idx == 1:
            ph.left, ph.top, ph.width, ph.height = left_coords
        elif idx == 2:
            ph.left, ph.top, ph.width, ph.height = right_coords
            
    if title_coords and slide.shapes.title:
        slide.shapes.title.left, slide.shapes.title.top, slide.shapes.title.width, slide.shapes.title.height = title_coords

def set_slide_notes(slide, notes_text):
    try:
        notes_slide = slide.notes_slide
        tf = notes_slide.notes_text_frame
        tf.text = notes_text
    except Exception as e:
        print(f"Error setting notes: {e}")

def add_top_columns_and_bottom_image_slide(prs, title_text, left_items, right_items, image_path,
                                           left_box_coords, right_box_coords, image_coords, title_coords=None):
    # Use Layout 1 (Title and Content)
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    set_slide_title(slide, title_text, title_coords)
    
    # Remove default body placeholder
    for ph in list(slide.placeholders):
        if ph.placeholder_format.idx != 0:
            sp = ph.element
            sp.getparent().remove(sp)
            
    # Column 1
    col1_box = slide.shapes.add_textbox(*left_box_coords)
    tf1 = col1_box.text_frame
    tf1.word_wrap = True
    tf1.margin_top = tf1.margin_bottom = tf1.margin_left = tf1.margin_right = Inches(0.02)
    first = True
    for text, level, bold in left_items:
        if first:
            p = tf1.paragraphs[0]
            first = False
        else:
            p = tf1.add_paragraph()
        p.text = text
        p.level = level
        p.font.name = 'Segoe UI'
        p.font.bold = bold
        if level == 0:
            p.font.size = Pt(11.5)
            p.space_before = Pt(2)
            p.space_after = Pt(1)
        else:
            p.font.size = Pt(9.5)
            p.space_after = Pt(1)
            make_bullet_paragraph(p, level)
            
    # Column 2
    col2_box = slide.shapes.add_textbox(*right_box_coords)
    tf2 = col2_box.text_frame
    tf2.word_wrap = True
    tf2.margin_top = tf2.margin_bottom = tf2.margin_left = tf2.margin_right = Inches(0.02)
    first = True
    for text, level, bold in right_items:
        if first:
            p = tf2.paragraphs[0]
            first = False
        else:
            p = tf2.add_paragraph()
        p.text = text
        p.level = level
        p.font.name = 'Segoe UI'
        p.font.bold = bold
        if level == 0:
            p.font.size = Pt(11.5)
            p.space_before = Pt(2)
            p.space_after = Pt(1)
        else:
            p.font.size = Pt(9.5)
            p.space_after = Pt(1)
            make_bullet_paragraph(p, level)
            
    # Add large centered image at the bottom
    if os.path.exists(image_path):
        left_img, top_img, width_img, height_img = image_coords
        slide.shapes.add_picture(image_path, left_img, top_img, width=width_img, height=height_img)
    else:
        print(f"Warning: Image not found at {image_path}")
        
    return slide

def main():
    prs = Presentation("thesis_presentation.pptx")
    delete_all_slides(prs)
    
    # Base figures path
    fig_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\figures"
    
    # Text colors for title slide and end slide (to contrast with white background)
    dark_title_color = RGBColor(30, 41, 59)    # Charcoal Dark Slate
    dark_text_color = RGBColor(71, 85, 105)    # Medium Slate Grey
    
    # ----------------------------------------------------
    # Slide 1: Title Slide (Layout 0) - Manually Styled
    # ----------------------------------------------------
    slide1 = prs.slides.add_slide(prs.slide_layouts[0])
    
    # Delete default placeholders to prevent template styling bugs
    for ph in list(slide1.placeholders):
        sp = ph.element
        sp.getparent().remove(sp)
        
    # Create custom title text box
    title_box = slide1.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(11.83), Inches(2.2))
    tf_t = title_box.text_frame
    tf_t.word_wrap = True
    tf_t.margin_top = Inches(0)
    tf_t.margin_bottom = Inches(0)
    tf_t.margin_left = Inches(0)
    tf_t.margin_right = Inches(0)
    
    title_lines = [
        "Generative Language Models versus",
        "Encoder-Based Language Models for",
        "Multilingual Phishing Email Detection"
    ]
    for i, line in enumerate(title_lines):
        if i == 0:
            p = tf_t.paragraphs[0]
        else:
            p = tf_t.add_paragraph()
        p.text = line
        p.font.name = 'Segoe UI'
        p.font.size = Pt(28)
        p.font.bold = True
        p.font.color.rgb = dark_title_color
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(2)
        
    # Create custom subtitle text box
    sub_box = slide1.shapes.add_textbox(Inches(0.75), Inches(4.0), Inches(11.83), Inches(2.5))
    tf_s = sub_box.text_frame
    tf_s.word_wrap = True
    tf_s.margin_top = Inches(0)
    tf_s.margin_bottom = Inches(0)
    tf_s.margin_left = Inches(0)
    tf_s.margin_right = Inches(0)
    
    sub_lines = [
        ("Candidate: Nesil Bor", True, 15, Pt(8)),
        ("Supervisor: Assist. Prof. Dr. Aybar Can Acar (METU)", False, 13, Pt(4)),
        ("Jury: Assoc. Prof. Dr. Cihangir Tezcan (METU), Assoc. Prof. Dr. Murat Aydos (Hacettepe Uni.)", False, 12, Pt(4)),
        ("September 2026 | METU Cyber Security", False, 12, Pt(0))
    ]
    for i, (text, bold, size, space) in enumerate(sub_lines):
        if i == 0:
            p = tf_s.paragraphs[0]
        else:
            p = tf_s.add_paragraph()
        p.text = text
        p.font.name = 'Segoe UI'
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = dark_text_color
        p.alignment = PP_ALIGN.LEFT
        p.space_after = space
        
    set_slide_notes(slide1, 
        "Good morning, and thank you for coming to my thesis defense. My name is Nesil Bor. "
        "My thesis topic is comparing generative language models and encoder language models for "
        "finding phishing emails in different languages. My advisor is Assistant Professor Aybar Can Acar. "
        "Today, I will show you my comparison. We wanted to see how small AI models work on local computers "
        "for email security. I want to thank my jury members, Dr. Cihangir Tezcan and Dr. Murat Aydos, "
        "for their time and help. Let's start with the problem that started this work."
    )
    
    # ----------------------------------------------------
    # Slide 2: Problem & Motivation (Layout 3 - Two Content)
    # ----------------------------------------------------
    slide2 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide2, "Problem Statement & Motivation")
    adjust_layout_coords(
        slide2, 
        (Inches(0.20), Inches(1.56), Inches(4.41), Inches(5.39)),
        (Inches(4.69), Inches(1.56), Inches(4.81), Inches(5.39)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.60))
    )
    left_items = [
        ("Linguistic Representation Gap", 0, True),
        ("Threat intelligence heavily focuses on English datasets.", 1, False),
        ("Turkish and low-resource languages are underrepresented, making them vulnerable to localized social engineering.", 1, False),
        ("Resource-Constrained Edge Deployment", 0, True),
        ("Endpoint/gateway security requires local model execution to ensure absolute data privacy.", 1, False),
        ("Must run on consumer-grade hardware without data leakage.", 1, False)
    ]
    populate_placeholder(slide2.placeholders[1], left_items)
    
    right_items = [
        ("Semantic Shift in Threats", 0, True),
        ("Modern spear-phishing bypasses traditional metadata filters (e.g. DMARC/URL blacklists) using persuasion narratives.", 1, False),
        ("Analyzing the semantic intent of the email body is necessary to recognize manipulative tactics.", 1, False),
        ("Decoder-only SLMs vs. Encoder Classifiers", 0, True),
        ("Small Language Models (SLMs) offer reasoning capacity but introduce formatting volatility and temporal latency.", 1, False),
        ("Lightweight bidirectional encoder classifiers represent a faster, more reliable alternative.", 1, False)
    ]
    populate_placeholder(slide2.placeholders[2], right_items)
    
    set_slide_notes(slide2,
        "First, why did we do this study? Phishing remains a major security threat. However, with the rapid rise "
        "and popularity of Generative AI in the industry, there is a strong push to use these generative models "
        "for automated tasks. We wanted to answer a critical industry question: 'Can these rapidly developing "
        "generative models reliably replace classic, lightweight encoder classifiers in email security pipelines?' "
        "This is especially important for local, on-premise deployments. Privacy is critical—companies and government "
        "offices cannot send private emails to cloud APIs like OpenAI. They must run models locally under strict VRAM limits. "
        "Furthermore, modern phishing attacks bypass classic filters using sophisticated persuasion tactics. "
        "Therefore, our study systematically benchmarks generative models against encoder models under a single hardware boundary, "
        "evaluating their advantages, disadvantages, speed, and format reliability."
    )

    # ----------------------------------------------------
    # Slide 3: NEW! Literature Review & Gaps (Layout 3 - Two Content)
    # ----------------------------------------------------
    slide3 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide3, "Literature Review & Research Gaps")
    adjust_layout_coords(
        slide3,
        (Inches(0.20), Inches(1.56), Inches(4.41), Inches(5.39)),
        (Inches(4.69), Inches(1.56), Inches(4.88), Inches(5.39)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.52))
    )
    left_items3 = [
        ("Traditional Phishing Detection", 0, True),
        ("High-Resource Focus", 1, True),
        ("Most past studies evaluate models only on English datasets like Enron or SpamAssassin.", 2, False),
        ("Cloud-Based Evaluation", 1, True),
        ("Prior works evaluate large models (e.g. GPT-4) via APIs, ignoring local deployment limits.", 2, False),
        ("Metadata Over-reliance", 1, True),
        ("Traditional systems rely heavily on sender reputation and URL blacklists.", 2, False)
    ]
    populate_placeholder(slide3.placeholders[1], left_items3)
    
    right_items3 = [
        ("Critical Gaps Addressed in This Thesis", 0, True),
        ("Linguistic Gap", 1, True),
        ("A complete lack of high-quality Turkish phishing data containing persuasion cues.", 2, False),
        ("Operational Gap", 1, True),
        ("Past research ignores VRAM memory bounds and inference speed, which are vital for real-time edge security.", 2, False),
        ("Black-Box Output Gap", 1, True),
        ("Standard security models output a binary decision with no explanation. Analysts cannot audit the decision.", 2, False)
    ]
    populate_placeholder(slide3.placeholders[2], right_items3)
    
    set_slide_notes(slide3,
        "We looked at past work and found a few big gaps. First, almost all papers use English datasets. "
        "There is almost no research on Turkish phishing. "
        "Second, most papers test very large models using the internet and APIs. They ignore the limits of local hardware. "
        "In a real company, you need to run things on your own local server. We need to know how models run on a single graphics card. "
        "Third, past papers did not measure memory usage or speed. But speed and memory are very important when you check "
        "thousands of emails. "
        "Finally, older models are like a black box. They do not explain why they flag an email. "
        "Our study solves these problems by testing local models, creating a Turkish dataset, and making an explanation tool."
    )

    # ----------------------------------------------------
    # Slide 4: NEW! Scope & Core Contributions (Layout 3 - Two Content)
    # ----------------------------------------------------
    slide4 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide4, "Thesis Scope & Research Contributions")
    adjust_layout_coords(
        slide4,
        (Inches(0.28), Inches(1.56), Inches(4.33), Inches(5.39)),
        (Inches(4.69), Inches(1.56), Inches(4.41), Inches(5.39)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.52))
    )
    left_items4 = [
        ("Scope of the Thesis", 0, True),
        ("Edge-Hardware Baseline", 1, True),
        ("All models evaluated on a single, local 16GB VRAM GPU to simulate real-world endpoint security.", 2, False),
        ("Focus on Social Engineering", 1, True),
        ("Detecting manipulative intent and persuasion principles rather than just keywords.", 2, False),
        ("Architectural Comparison", 1, True),
        ("Comparing 14 generative models (Decoders) and 11 classification models (Encoders).", 2, False)
    ]
    populate_placeholder(slide4.placeholders[1], left_items4)
    
    right_items4 = [
        ("Core Contributions", 0, True),
        ("1. OLTA-TR Dataset", 1, True),
        ("We built the first structured Turkish phishing corpus based on Cialdini's persuasion psychology.", 2, False),
        ("2. Empirical Benchmark", 1, True),
        ("A systematic audit of 25 models, measuring accuracy, F1, speed, VRAM, and output format stability.", 2, False),
        ("3. Dual-Layer XAI (DLIF)", 1, True),
        ("A visual and textual interpretability tool that explains model decisions for security teams.", 2, False)
    ]
    populate_placeholder(slide4.placeholders[2], right_items4)
    
    set_slide_notes(slide4,
        "Let's talk about the scope and contributions of my thesis. For our setup, we used a single graphics card "
        "with 16 gigabytes of memory. This is a realistic setup for a normal company. "
        "We do not look for simple spam words. We look for smart tricks that try to fool people. "
        "We compared 14 generative models and 11 encoder models. "
        "We have three main contributions. First, we created the OLTA-TR dataset. This is the first Turkish phishing "
        "dataset designed around persuasion principles. Second, we tested 25 different models. "
        "We measured their accuracy, speed, memory, and formatting errors. Third, we built an explainability tool "
        "called DLIF. This tool helps security teams understand and trust the AI's decisions."
    )

    # ----------------------------------------------------
    # Slide 5: Research Questions (Layout 3 - Two Content)
    # ----------------------------------------------------
    slide5 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide5, "Research Questions & Objectives")
    adjust_layout_coords(
        slide5,
        (Inches(0.20), Inches(1.56), Inches(4.41), Inches(5.39)),
        (Inches(4.69), Inches(1.56), Inches(4.81), Inches(5.39)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.52))
    )
    left_items = [
        ("RQ1: Edge Hardware Viability", 0, True),
        ("Can small, local language models (<= 3B parameters) reliably perform binary classification on consumer-grade hardware under a 16GB VRAM limit?", 1, False),
        ("RQ2: Integration Reliability & Aligned Bias", 0, True),
        ("How does the conversational 'helpfulness bias' of generative models affect their integration into automated defense pipelines?", 1, False)
    ]
    populate_placeholder(slide5.placeholders[1], left_items)
    
    right_items = [
        ("RQ3: Monolingual Scaling vs. Multilingual Generalization", 0, True),
        ("Does scaling up parameters on a single local language (Turkish) yield better results than using multilingual pre-trained transfer models?", 1, False),
        ("RQ4: Decision Explainability", 0, True),
        ("Can we bridge the 'black-box' gap in security models by combining visual attention maps (intuition) and causal text rationales (reasoning)?", 1, False)
    ]
    populate_placeholder(slide5.placeholders[2], right_items)
    
    set_slide_notes(slide5,
        "We have four main research questions. First, can we run these models on normal, local computers with "
        "less than 16 gigabytes of memory? "
        "Second, does conversational training hurt generative models? If a model is trained to be a polite assistant, "
        "does it struggle to give a simple 'yes' or 'no' answer in an automatic system? "
        "Third, is it better to use a model trained only on Turkish, or do models that know many languages work better? "
        "And fourth, can we make these models transparent so security teams can check their work? "
        "We will answer these questions with our results."
    )

    # ----------------------------------------------------
    # Slide 6: Dataset Design - Academic & OLTA-TR (Merged Slide 4)
    # ----------------------------------------------------
    left_items6 = [
        ("MeAJOR Academic Benchmarks", 0, True),
        ("Extracted assets from Joint Open-source Repositories.", 1, False),
        ("173,394 balanced emails (52.7% Phishing / 47.3% Clean).", 1, False),
        ("Subsets: TREC Spam Track, Nazario, Nigerian Fraud.", 1, False)
    ]
    right_items6 = [
        ("OLTA-TR Turkish Dataset", 0, True),
        ("First parametric, Turkish phishing corpus (18,305 samples).", 1, False),
        ("Generated using DeepSeek-V3.1, DeepSeek-R1, GPT-oss, Gemini Flash.", 1, False),
        ("Persuasion: Mapped to Cialdini's 7 Principles.", 1, False),
        ("Triggers: Authority (executives/IT), Urgency (immediate action), Reciprocity (vouchers).", 2, False),
        ("Openly published on Zenodo (DOI: 10.5281/zenodo.19472163).", 1, False)
    ]
    slide6 = add_top_columns_and_bottom_image_slide(
        prs, 
        "Dataset Design: Benchmarks & OLTA-TR", 
        left_items6, 
        right_items6, 
        os.path.join(fig_dir, "dataset_dashboard.png"),
        (Inches(0.23), Inches(0.83), Inches(6.00), Inches(0.76)),
        (Inches(5.16), Inches(0.78), Inches(6.00), Inches(1.80)),
        (Inches(1.30), Inches(1.86), Inches(6.97), Inches(4.80)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.44))
    )
    
    set_slide_notes(slide6,
        "Now, let's look at our datasets. We used two main sources. "
        "First, we made the MeAJOR dataset. This is a collection of over 173,000 English emails. "
        "We removed old emails like the Enron dataset to make sure the data is modern. "
        "Second, to fix the Turkish data gap, we created the OLTA-TR dataset. It is hard to find real phishing emails "
        "due to privacy, so we generated over 18,000 high-quality Turkish emails using Gemini and DeepSeek. "
        "We used Cialdini's seven principles of persuasion to guide this generation process. These principles are psychological "
        "triggers used in social engineering to manipulate victims: "
        "1) Authority, where emails impersonate management or IT departments; "
        "2) Urgency and Scarcity, which push the victim to act quickly, for example, warning of immediate account suspension; "
        "3) Reciprocity, which offers a fake benefit like a reward voucher to trigger compliance; "
        "and 4) Social Proof, which exploits colleague compliance. "
        "By mapping these persuasion categories across six business domains, we created a highly realistic attack corpus. "
        "Finally, we published this dataset openly on Zenodo to support future research in the cybersecurity community."
    )

    # ----------------------------------------------------
    # Slide 7: Preprocessing & Truncation (Layout 3 + Visual)
    # ----------------------------------------------------
    left_items7 = [
        ("Noise Reduction & Cleaning", 0, True),
        ("Removed headers (SPF, DKIM, Received-SPF) to force semantic modeling.", 1, False),
        ("Normalized links to generic URL placeholders.", 1, False),
        ("Subject Line Imputation", 0, True),
        ("22,554 empty subjects filled with a special '[NO SUBJECT]' token.", 1, False)
    ]
    right_items7 = [
        ("The 'Head+Tail' Truncation Method", 0, True),
        ("Keep first 15,000 and last 15,000 characters, merging them while discarding the middle body.", 1, False),
        ("Result: Preserves critical social engineering cues while preventing VRAM overflow.", 1, False)
    ]
    slide7 = add_top_columns_and_bottom_image_slide(
        prs, 
        "Preprocessing & Truncation Strategy", 
        left_items7, 
        right_items7, 
        os.path.join(fig_dir, "body_length_kde.png"),
        (Inches(0.20), Inches(0.98), Inches(5.44), Inches(1.24)),
        (Inches(5.39), Inches(0.98), Inches(4.17), Inches(0.99)),
        (Inches(2.09), Inches(2.65), Inches(6.17), Inches(3.87)),
        (Inches(0.50), Inches(0.05), Inches(8.09), Inches(0.55))
    )
    
    set_slide_notes(slide7,
        "Before training, we cleaned the emails. We removed technical headers like SPF and DKIM, "
        "which are security systems that verify the sender's identity. We remove them because attackers "
        "can fake these headers, and we want the models to focus on the actual email text, not on metadata. "
        "We also changed all links to a simple placeholder. "
        "A big challenge was email length. Some emails were huge—up to 1.6 million characters. If we load them directly, "
        "they crash the graphics card. To fix this, we created the 'Head-and-Tail' method. "
        "We keep the first 15,000 characters and the last 15,000 characters, and cut out the middle. "
        "This keeps the text small enough for memory, but keeps the start and the end where attackers put their tricks and links."
    )

    # ----------------------------------------------------
    # Slide 8: Methodology - Model Selection (Layout 3 - Two Content)
    # ----------------------------------------------------
    slide8 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide8, "Methodology: Model Selection (25 Models)")
    adjust_layout_coords(
        slide8,
        (Inches(0.44), Inches(1.47), Inches(4.11), Inches(5.39)),
        (Inches(4.77), Inches(1.47), Inches(3.83), Inches(5.39)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.60))
    )
    left_items = [
        ("Generative Paradigm (14 Models)", 0, True),
        ("Multilingual Reasoners", 1, True),
        ("Qwen2.5 (0.5B to 2B), Qwen3-0.6B, Gemma-3 (270M to 1B).", 2, False),
        ("On-Device Specialists", 1, True),
        ("SmolLM-135M, Granite-4.0-350m, Llama-3.2-1B-Instruct, Phi-3-mini.", 2, False),
        ("SSM / Hybrids & Local", 1, True),
        ("Falcon-H1-Tiny-90M, Granite-H-350M, LFM2.5-1.2B, Kumru-2B.", 2, False)
    ]
    populate_placeholder(slide8.placeholders[1], left_items)
    right_items = [
        ("Classification Paradigm (11 Models)", 0, True),
        ("Monolingual Turkish Baselines", 1, True),
        ("BERTurk (110M), DistilBERT-Turkish (68M), SindBERT-Base (126M), SindBERT-Large (357M).", 2, False),
        ("Classical Multilingual", 1, True),
        ("XLM-RoBERTa-Base (278M), mDeBERTa-v3-base (278M).", 2, False),
        ("Next-Generation Encoders", 1, True),
        ("ModernBERT-Base (149M), ModernBERT-Large (395M), mmBERT-Small (140M), mmBERT-Base (307M), TabiBERT (400M).", 2, False)
    ]
    populate_placeholder(slide8.placeholders[2], right_items)
    
    set_slide_notes(slide8,
        "We tested 25 different models to get a clear comparison. On the generative side, we chose 14 models. "
        "These include models like Qwen, Gemma, Llama, and Phi. We also tested newer architectures like Falcon-H1, "
        "which is a State Space Model, and Kumru, which is a Turkish generative model. "
        "On the encoder side, we chose 11 models. This includes Turkish models like BERTurk and SindBERT, "
        "and multilingual models like XLM-RoBERTa, ModernBERT, and mmBERT."
    )

    # ----------------------------------------------------
    # Slide 9: Methodology - Hyperparameters (Layout 3 + Visual)
    # ----------------------------------------------------
    left_items9 = [
        ("Generative QLoRA Settings", 0, True),
        ("Quantization: NF4 (4-bit) for models > 1.5B parameters.", 1, False),
        ("LoRA parameters: Rank (r)=16, Alpha (a)=16, Dropout=0.", 1, False),
        ("Target modules: All linear projections.", 1, False),
        ("Optimizer: 8-bit AdamW, learning rate 2e-4, 1 epoch via SFTTrainer.", 1, False)
    ]
    right_items9 = [
        ("Encoder Full Fine-Tuning", 0, True),
        ("Full Weight Update of all layers (no quantization/adapters).", 1, False),
        ("Optimizer: standard AdamW, learning rate 2e-5.", 1, False),
        ("Weight decay: 0.01 to prevent overfitting.", 1, False)
    ]
    slide9 = add_top_columns_and_bottom_image_slide(
        prs, 
        "Methodology: Hyperparameters & Training", 
        left_items9, 
        right_items9, 
        os.path.join(fig_dir, "qlora_pipeline_last.png"),
        (Inches(0.24), Inches(1.19), Inches(4.89), Inches(0.93)),
        (Inches(5.31), Inches(1.22), Inches(6.00), Inches(0.76)),
        (Inches(1.54), Inches(2.45), Inches(7.20), Inches(4.12)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.52))
    )
    
    set_slide_notes(slide9,
        "To be fair, we trained all models on one graphics card. Generative models are big, so we could not train "
        "all their weights on our 16 gigabyte memory limit. Instead, we used QLoRA training with 4-bit quantization, "
        "which is a shortcut method that only updates a small part of the model to save memory. "
        "We targeted all linear layers and trained them for one epoch, which means one full cycle of the training data. "
        "For the encoder models, since they are much smaller, we did not need quantization or LoRA. "
        "We simply trained all their weights for one epoch. This is a big difference: encoders allow full training "
        "on normal hardware, but generative models need shortcuts like QLoRA."
    )

    # ----------------------------------------------------
    # Slide 10: Results - Zero-Shot & Aligned Bias (Layout 3 + Visual)
    # ----------------------------------------------------
    left_items10 = [
        ("Helpfulness Alignment Bias", 0, True),
        ("Aligned LLMs prioritize conversational responses over format constraints.", 1, False),
        ("Qwen3-0.6B had 98.5% accuracy on correctly formatted outputs but failed constraints 74.1% of the time.", 1, False)
    ]
    right_items10 = [
        ("Linguistic Explanation Bias", 0, True),
        ("Global models (Llama, Qwen) often responded in English when prompted in Turkish.", 1, False),
        ("Kumru-2B was stable in its native Turkish domain but rose to 30% formatting errors on the Mixed set.", 1, False),
        ("Operational Risk: Verbose answers crash automated gateway parsers.", 1, False)
    ]
    slide10 = add_top_columns_and_bottom_image_slide(
        prs, 
        "Results: Zero-Shot & Aligned Bias", 
        left_items10, 
        right_items10, 
        os.path.join(fig_dir, "format_errors.png"),
        (Inches(0.50), Inches(1.20), Inches(4.19), Inches(0.90)),
        (Inches(4.76), Inches(1.20), Inches(4.74), Inches(1.24)),
        (Inches(1.30), Inches(2.73), Inches(7.20), Inches(3.93)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.52))
    )
    
    set_slide_notes(slide10,
        "Our first big finding was in the zero-shot tests—which means testing the models directly without any training. "
        "Generative models are trained to be helpful assistants. "
        "Because of this, they struggle to output just a single number like 0 or 1. Instead, they write long answers "
        "like 'This email is phishing because...'. In an automatic gateway, these long answers break the system. "
        "For example, Qwen3 was very accurate when it followed instructions, but it failed the format rule 74% of the time. "
        "We also saw models switch languages, replying in English to Turkish emails. Kumru, the Turkish model, "
        "worked well on Turkish but made 30% formatting errors on English text."
    )

    # ----------------------------------------------------
    # Slide 11: Results - LoRA Fine-Tuning (Layout 3 + Visual)
    # ----------------------------------------------------
    left_items11 = [
        ("Floor & Ceiling of Capacity", 0, True),
        ("SmolLM-135M reached a 96.5% F1-score using only 0.24 GB VRAM post-training, proving feasibility for edge filters.", 1, False),
        ("TinyLlama-1.1B reached the performance ceiling at 98.9% F1 (2.00 GB VRAM).", 1, False),
        ("Larger models (>1.5B) yielded minimal F1 improvements.", 1, False)
    ]
    right_items11 = [
        ("The SSM/Hybrid Adaptability Failure", 0, True),
        ("Standard LoRA disrupted recurrent memory states of Mamba and Liquid architectures.", 1, False),
        ("Falcon-H1-Tiny-90M formatting errors rose from 32% to 75% post-training.", 1, False)
    ]
    slide11 = add_top_columns_and_bottom_image_slide(
        prs, 
        "Results: LoRA Capacity & SSM Failures", 
        left_items11, 
        right_items11, 
        os.path.join(fig_dir, "vram_distribution.png"),
        (Inches(0.50), Inches(1.20), Inches(4.74), Inches(1.08)),
        (Inches(5.31), Inches(1.20), Inches(3.87), Inches(0.90)),
        (Inches(1.23), Inches(2.57), Inches(7.54), Inches(4.11)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.52))
    )
    
    set_slide_notes(slide11,
        "When we trained the generative models, we saw clear limits. SmolLM-135M showed that local use is possible. "
        "It got a 96.5% F1-score—which is our main metric for accuracy—using only 0.24 gigabytes of memory. "
        "TinyLlama hit the limit at a 98.9% F1-score. "
        "Making the models bigger did not give better results, but used more memory and time. "
        "Also, we had a major failure with State Space Models like Falcon-H1. Standard LoRA broke their running memory, "
        "which is the continuous state that tracks sequence context. "
        "Because of this, Falcon-H1's formatting errors rose from 32% to 75% after training. "
        "This shows that these new models need special adapters."
    )

    # ----------------------------------------------------
    # Slide 12: Results - Encoder-Only Paradigm (Layout 3 + Visual)
    # ----------------------------------------------------
    left_items12 = [
        ("Zero Formatting Errors", 0, True),
        ("All 11 encoders achieved exactly 0 formatting errors by design.", 1, False),
        ("Top Performer: mmBERT-base (307M)", 0, True),
        ("Reached study-wide peak F1-score of 99.49% on the Mixed set and 99.33% on the Turkish set, using only 1.17 GB VRAM.", 1, False)
    ]
    right_items12 = [
        ("Edge Performance: DistilBERT-Turkish", 0, True),
        ("Processed Turkish set in 9.1 seconds—120x faster than equivalent decoders.", 1, False),
        ("Overfitting Paradox", 0, True),
        ("Scaling monolingual Turkish models (SindBERT-Large) caused a performance drop due to lexical memorization.", 1, False)
    ]
    slide12 = add_top_columns_and_bottom_image_slide(
        prs, 
        "Results: Encoder-Only Superiority", 
        left_items12, 
        right_items12, 
        os.path.join(fig_dir, "latency_vs_f1.png"),
        (Inches(0.20), Inches(1.23), Inches(4.42), Inches(0.98)),
        (Inches(4.76), Inches(1.23), Inches(4.80), Inches(1.14)),
        (Inches(1.39), Inches(2.57), Inches(7.20), Inches(4.32)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.52))
    )
    
    set_slide_notes(slide12,
        "In contrast, encoder models were much better. First, they had zero formatting errors because they use "
        "a classification head, which is a direct decision-making layer at the end of the model. "
        "Our best model was mmBERT-base. It got a 99.49% F1-score using only 1.17 gigabytes of memory. "
        "For fast filtering, DistilBERT-Turkish was extremely fast. It checked the Turkish data in just 9 seconds. "
        "This is 120 times faster than generative models. "
        "We also saw that bigger Turkish-only models like SindBERT-Large got worse results. They overfit by memorizing "
        "specific Turkish words. Multilingual models like mmBERT were much more stable because phishing detection is about "
        "finding the attacker's intent, not checking spelling."
    )

    slide13 = prs.slides.add_slide(prs.slide_layouts[1])
    set_slide_title(slide13, "Quantitative Comparison of Best Models")
    
    # Remove default body placeholders in Layout 1
    for ph in list(slide13.placeholders):
        if ph.placeholder_format.idx != 0:
            sp = ph.element
            sp.getparent().remove(sp)
    
    left_t = Inches(0.5)
    top_t = Inches(1.6)
    width_t = Inches(8.67)
    height_t = Inches(4.83)
    
    table_shape = slide13.shapes.add_table(7, 7, left_t, top_t, width_t, height_t)
    table = table_shape.table
    
    # Set custom column widths scaled to 8.67 inches total width
    table.columns[0].width = Inches(1.55) # Model
    table.columns[1].width = Inches(1.27) # Paradigm
    table.columns[2].width = Inches(0.85) # Params
    table.columns[3].width = Inches(1.06) # F1 (Turkish)
    table.columns[4].width = Inches(1.06) # F1 (Mixed)
    table.columns[5].width = Inches(1.06) # VRAM (GB)
    table.columns[6].width = Inches(1.83) # Format Errors (TR / Mix)
    
    # Header styling
    headers = ["Model", "Paradigm", "Params", "F1 (Turkish)", "F1 (Mixed)", "VRAM (GB)", "Format Errors (TR/Mix)"]
    for col_idx, text in enumerate(headers):
        cell = table.cell(0, col_idx)
        cell.text = text
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.font.name = 'Segoe UI'
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(30, 41, 59)
        
    # Table data
    data = [
        ["mmBERT-base", "Encoder (FT)", "307M", "99.33%", "99.49%", "1.17 GB", "0 / 0"],
        ["ModernBERT-large", "Encoder (FT)", "395M", "98.67%", "99.36%", "1.51 GB", "0 / 0"],
        ["DistilBERT-Turkish", "Encoder (FT)", "68M", "98.42%", "95.73%", "0.28 GB", "0 / 0"],
        ["Qwen3.5-2B", "Decoder (LoRA)", "2.0B", "93.22%", "70.52%", "3.43 GB", "158 / 4,972"],
        ["TinyLlama-1.1B", "Decoder (LoRA)", "1.1B", "98.11%", "73.64%", "2.00 GB", "12 / 4,434"],
        ["Kumru-2B", "Decoder (LoRA)", "2.0B", "98.14%", "68.16%", "4.37 GB", "7 / 5,354"]
    ]
    
    for row_idx, row_data in enumerate(data, start=1):
        is_encoder = "Encoder" in row_data[1]
        for col_idx, val in enumerate(row_data):
            cell = table.cell(row_idx, col_idx)
            cell.text = val
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            if col_idx == 0:
                p.alignment = PP_ALIGN.LEFT
            else:
                p.alignment = PP_ALIGN.CENTER
            p.font.name = 'Segoe UI'
            p.font.size = Pt(10.5)
            p.font.bold = is_encoder
            
            cell.fill.solid()
            if is_encoder:
                cell.fill.fore_color.rgb = RGBColor(241, 245, 249)
                p.font.color.rgb = RGBColor(15, 23, 42)
            else:
                cell.fill.fore_color.rgb = RGBColor(255, 255, 255)
                p.font.color.rgb = RGBColor(71, 85, 105)
                
    set_slide_notes(slide13,
        "This table shows the comparison of the best models. The top three rows are encoder models, and the bottom "
        "three are generative models. You can see a huge difference in formatting errors. The generative models "
        "made thousands of errors. For example, Kumru-2B had over 5,300 errors on the Mixed dataset, "
        "which contains both English and Turkish emails. "
        "Encoders had zero formatting errors. Also, encoders got higher F1-scores while using much less memory. "
        "mmBERT-base used only 1.17 gigabytes of memory, while Kumru used 4.37. "
        "This table shows why encoders are the best choice for local gateways."
    )
 
    # ----------------------------------------------------
    # Slide 14: Qualitative Analysis & Persuasion (Layout 3 - Two Content)
    # ----------------------------------------------------
    slide14 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide14, "Qualitative Error Analysis: Social Engineering")
    adjust_layout_coords(
        slide14,
        (Inches(0.50), Inches(1.56), Inches(4.11), Inches(5.39)),
        (Inches(4.69), Inches(1.56), Inches(3.83), Inches(5.39)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.52))
    )
    left_items = [
        ("The Urgency Trap", 0, True),
        ("Sub-billion causal models failed to distinguish legitimate IT alerts from urgent phishing warnings.", 1, False),
        ("Formal tone and grammatically perfect text in IT warnings bypassed causal predictions.", 1, False),
        ("The Authority Paradox", 0, True),
        ("Gemma and Phi showed inherent 'obedient bias'.", 1, False),
        ("Authoritative greetings ('Board of Directors urgent request') caused models to classify emails as safe (Class 0), ignoring subsequent threats.", 1, False)
    ]
    populate_placeholder(slide14.placeholders[1], left_items)
    right_items = [
        ("Bidirectional Attention Resilience", 0, True),
        ("Masked encoder models (SindBERT, ModernBERT) were highly resistant to these social engineering tricks.", 1, False),
        ("Bidirectional self-attention layers simultaneously correlate the authoritative tone with the subsequent financial transaction anomaly.", 1, False),
        ("Prevents local context manipulation that deceives left-to-right causal decoders.", 1, False)
    ]
    populate_placeholder(slide14.placeholders[2], right_items)
    
    set_slide_notes(slide14,
        "We also looked at how models handle tricks like social engineering. We found two main errors in generative models. "
        "First, the 'Urgency Trap'. Small models flag safe IT emails as phishing if they use urgent words like 'immediately'. "
        "Second, the 'Authority Paradox'. Since they are trained to obey, if a phishing email starts with 'This is an urgent "
        "request from the Board of Directors', the model believes it and says the email is safe, ignoring the bad link. "
        "Encoders do not make this mistake. They look at the whole text at once. They connect the authoritative tone with the "
        "bad link and catch the threat."
    )

    # ----------------------------------------------------
    # Slide 15: Explainability - Dual-Layer XAI (DLIF) Methodology
    # ----------------------------------------------------
    slide15 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide15, "Explainability: Dual-Layer XAI (DLIF)")
    adjust_layout_coords(
        slide15,
        (Inches(0.50), Inches(1.56), Inches(4.11), Inches(5.39)),
        (Inches(4.69), Inches(1.56), Inches(3.83), Inches(5.39)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.52))
    )
    left_items15 = [
        ("Dual-Layer Interpretability Framework", 0, True),
        ("Combines mmBERT attention weights (Intuition Layer) and Llama-3.2 chain-of-thought (Reasoning Layer).", 1, False),
        ("Aims to prevent 'right for the wrong reason' errors in automated email classification.", 1, False),
        ("Turkish Character Reconstruction", 0, True),
        ("Fragment-merging pipeline prevents character split bugs (ı, ş, ğ) on visual heatmaps.", 1, False),
        ("Maps raw sub-byte tokens back to clean human-readable words.", 1, False)
    ]
    populate_placeholder(slide15.placeholders[1], left_items15)
    
    right_items15 = [
        ("Visual Intuition vs. Causal Reasoning", 0, True),
        ("Intuition: Attention maps highlight semantic anchors (e.g. urgency words).", 1, False),
        ("Reasoning: Causal decoders verbalize the step-by-step logic behind the threat decision.", 1, False),
        ("Diagnosing Shortcut Biases", 0, True),
        ("The text explanations generated by Llama-3.2 allowed us to identify the 'Link Sensitivity' shortcut bias.", 1, False),
        ("Mitigates black-box risks, making decisions auditable for security analysts.", 1, False)
    ]
    populate_placeholder(slide15.placeholders[2], right_items15)
    
    set_slide_notes(slide15,
        "To help security teams trust these models, we built a tool called DLIF. It combines visual maps and text "
        "explanations. The first part is the 'Intuition Layer'. We extract attention weights from mmBERT to show which words "
        "the model focused on. The second part is the 'Reasoning Layer'. We pass the email to Llama-3.2, and it writes a simple "
        "explanation of why the email is bad. We also fixed a Turkish language issue. The tokenizer, which is the system that "
        "breaks text into smaller pieces for the AI, broke Turkish letters like 'ı' and 'ş', making visual maps look broken. "
        "We wrote a script to merge these letters back into clean Turkish words. Let's see how this looks."
    )

    # ----------------------------------------------------
    # Slide 16: DLIF Qualitative Example: Safe Email - Full Width Centered
    # ----------------------------------------------------
    slide16 = prs.slides.add_slide(prs.slide_layouts[1])
    set_slide_title(slide16, "DLIF Qualitative Example: Safe Email", (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.49)))
    
    # Remove default body placeholders in Layout 1
    for ph in list(slide16.placeholders):
        if ph.placeholder_format.idx != 0:
            sp = ph.element
            sp.getparent().remove(sp)
            
    img1_path = os.path.join(fig_dir, "phishing_interpretability_final_1.png")
    
    if os.path.exists(img1_path):
        left_img = Inches(2.43)
        top_img = Inches(0.65)
        width_img = Inches(5.14)
        height_img = Inches(6.41)
        slide16.shapes.add_picture(img1_path, left_img, top_img, width=width_img, height=height_img)
    else:
        print("Warning: Safe email interpretability image was missing.")
        
    set_slide_notes(slide16,
        "Here is the first example from our DLIF tool, showing a safe email. On the left column of the image, we see "
        "mmBERT's visual attention, and on the right, Llama's visual attention. At the bottom is Llama's text explanation. "
        "For this safe email, mmBERT correctly predicts it is legitimate, focusing on normal words like 'Sayın Prof. Dr.'. "
        "However, Llama-3.2 incorrectly predicts phishing. The visual heatmap on the right shows exactly why: Llama's attention "
        "is focused heavily on the link placeholder at the bottom. This visually proves the 'Link Sensitivity Bias', "
        "where generative models overreact simply to the presence of a link. Llama's text explanation at the bottom also "
        "shows it flagged the email because of the link, despite noting it looks like a normal meeting invite."
    )

    # ----------------------------------------------------
    # Slide 16b: DLIF Qualitative Example: Phishing Email - Full Width Centered
    # ----------------------------------------------------
    slide16b = prs.slides.add_slide(prs.slide_layouts[1])
    set_slide_title(slide16b, "DLIF Qualitative Example: Phishing Email", (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.44)))
    
    # Remove default body placeholders in Layout 1
    for ph in list(slide16b.placeholders):
        if ph.placeholder_format.idx != 0:
            sp = ph.element
            sp.getparent().remove(sp)
            
    img2_path = os.path.join(fig_dir, "phishing_interpretability_final_3.png")
    
    if os.path.exists(img2_path):
        left_img = Inches(2.40)
        top_img = Inches(0.68)
        width_img = Inches(4.96)
        height_img = Inches(6.37)
        slide16b.shapes.add_picture(img2_path, left_img, top_img, width=width_img, height=height_img)
    else:
        print("Warning: Phishing email interpretability image was missing.")
        
    set_slide_notes(slide16b,
        "Here is the second example, showing a phishing email. Again, we have mmBERT on the left, Llama on the right, "
        "and the generated text explanation at the bottom. In this case, both mmBERT and Llama-3.2 correctly predict "
        "phishing. They both focus on threat-related words like 'güvenlik problemi' (meaning 'security problem') and "
        "'hemen' (meaning 'immediately'), as well as the link itself. Llama's text explanation at the bottom explains "
        "that the email attempts to access user data by creating a fake security alert and a false sense of urgency."
    )

    # ----------------------------------------------------
    # Slide 17: Conclusions, Limitations & Future Work (Merged Slide 15 - Layout 3)
    # ----------------------------------------------------
    slide17 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide17, "Conclusions, Limitations & Future Work")
    adjust_layout_coords(
        slide17,
        (Inches(0.48), Inches(1.23), Inches(4.11), Inches(5.39)),
        (Inches(4.99), Inches(1.23), Inches(3.83), Inches(5.39)),
        (Inches(0.50), Inches(0.16), Inches(8.09), Inches(0.52))
    )
    left_items = [
        ("Conclusions & Contributions", 0, True),
        ("Encoders (<500M) represent the optimal edge choice, beating decoders in accuracy, speed, and format safety.", 1, False),
        ("Phishing is an intent task; multilingual training (mmBERT) provides greater stability than monolingual scaling.", 1, False),
        ("Key Contributions: 25-model benchmark, OLTA-TR persuasion corpus, DLIF pipeline.", 1, False),
        ("Evaluation Limitations", 0, True),
        ("Windows restricted training to standard SFTTrainer, lacking Linux-exclusive Unsloth optimizations.", 1, False),
        ("GPU constrained to single 16GB VRAM, limiting models to <= 4B parameters.", 1, False)
    ]
    populate_placeholder(slide17.placeholders[1], left_items)
    
    right_items = [
        ("Future Research Directions", 0, True),
        ("Multimodal Phishing Detection", 1, True),
        ("Integrate lightweight vision-language models to detect visual phishing vectors like QR codes (Quishing) and PDF macros.", 2, False),
        ("Ultra-Quantized Architectures", 1, True),
        ("Evaluate ternary and 1-bit models (BitNet b1.58, Bonsai 8B) on dedicated NPUs to bridge the generative speed gap.", 2, False),
        ("Green AI Metrics", 1, True),
        ("Measure physical power consumption (Watts) for edge deployments to evaluate hardware sustainability.", 2, False)
    ]
    populate_placeholder(slide17.placeholders[2], right_items)
    
    set_slide_notes(slide17,
        "To summarize, our systematic benchmark directly answers this industry question: despite the hype around Generative AI, "
        "small encoder-only models under 500 million parameters remain the optimal choice for local edge email gateways. "
        "They offer zero formatting errors, much faster speed, and a significantly lower VRAM footprint. While generative models "
        "are highly capable of providing detailed reasoning and explanations—which we utilized in our DLIF explanation tool—they "
        "are too slow and format-unstable to act as direct, first-line security filters. Thus, a hybrid setup where encoders "
        "do the initial filtering and generative models explain flagged items represents the future of local security pipelines. "
        "Lastly, our future work aims to evaluate ultra-quantized generative models on dedicated NPUs, explore multimodal "
        "threats like QR codes, and measure physical power consumption in Watts to promote Green AI."
    )

    # ----------------------------------------------------
    # Slide 18: Thank You & Q&A (Layout 0) - Manually Styled
    # ----------------------------------------------------
    slide18 = prs.slides.add_slide(prs.slide_layouts[0])
    
    # Delete default placeholders
    for ph in list(slide18.placeholders):
        sp = ph.element
        sp.getparent().remove(sp)
        
    # Custom Title box
    t_box = slide18.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(11.83), Inches(1.5))
    tf_t18 = t_box.text_frame
    tf_t18.word_wrap = True
    tf_t18.margin_top = Inches(0)
    tf_t18.margin_bottom = Inches(0)
    tf_t18.margin_left = Inches(0)
    tf_t18.margin_right = Inches(0)
    
    p_t18 = tf_t18.paragraphs[0]
    p_t18.text = "Thank You for Your Time!"
    p_t18.font.name = 'Segoe UI'
    p_t18.font.size = Pt(36)
    p_t18.font.bold = True
    p_t18.font.color.rgb = dark_title_color
    p_t18.alignment = PP_ALIGN.LEFT
    
    # Custom Subtitle box
    s_box = slide18.shapes.add_textbox(Inches(0.75), Inches(3.2), Inches(11.83), Inches(2.5))
    tf_s18 = s_box.text_frame
    tf_s18.word_wrap = True
    tf_s18.margin_top = Inches(0)
    tf_s18.margin_bottom = Inches(0)
    tf_s18.margin_left = Inches(0)
    tf_s18.margin_right = Inches(0)
    
    qa_lines = [
        ("Questions & Comments?", True, 20, Pt(12)),
        ("Candidate: Nesil Bor | nesil.bor@metu.edu.tr", False, 13, Pt(4)),
        ("Cyber Security Program | METU", False, 13, Pt(0))
    ]
    for i, (text, bold, size, space) in enumerate(qa_lines):
        if i == 0:
            p = tf_s18.paragraphs[0]
        else:
            p = tf_s18.add_paragraph()
        p.text = text
        p.font.name = 'Segoe UI'
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = dark_text_color
        p.alignment = PP_ALIGN.LEFT
        p.space_after = space
        
    set_slide_notes(slide18,
        "Thank you very much for your time and for listening to my presentation. "
        "I want to thank my advisor, Dr. Aybar Can Acar, and the jury members for their help. "
        "I am now ready for your questions and comments."
    )

    # Save presentation
    prs.save("thesis_presentation.pptx")
    print("Templated presentation saved successfully as thesis_presentation.pptx!")

if __name__ == "__main__":
    main()
