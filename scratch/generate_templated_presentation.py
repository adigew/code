import collections
import collections.abc
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

def delete_all_slides(prs):
    for i in range(len(prs.slides)-1, -1, -1):
        slide_id = prs.slides._sldIdLst[i].id
        prs.part.drop_rel(prs.slides._sldIdLst[i].rId)
        del prs.slides._sldIdLst[i]

def set_slide_title(slide, text):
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

def set_slide_notes(slide, notes_text):
    try:
        notes_slide = slide.notes_slide
        tf = notes_slide.notes_text_frame
        tf.text = notes_text
    except Exception as e:
        print(f"Error setting notes: {e}")

def main():
    prs = Presentation("tez_sunum.pptx")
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
        "Good morning, and thank you for joining my thesis defense today. I'm Nesil Bor. "
        "My thesis is titled 'Generative Language Models versus Encoder-Based Language Models for "
        "Multilingual Phishing Email Detection,' and I've been supervised by Assistant Professor Aybar Can Acar. "
        "In this work, we wanted to look at how different types of language models—both generative and encoder-based—compare "
        "when we try to deploy them locally for phishing detection."
    )
    
    # ----------------------------------------------------
    # Slide 2: Problem & Motivation (Layout 3 - Two Content)
    # ----------------------------------------------------
    slide2 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide2, "Problem Statement & Motivation")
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
        "To start, let's look at why this matters. First, almost all current phishing detection datasets are in English. "
        "This leaves other languages, like Turkish, highly vulnerable to targeted attacks. Second, if you're running "
        "email security for an organization, you can't just send all private emails to an external cloud API. "
        "You need to run these models locally, on your own hardware, which means we have strict VRAM limits. "
        "Finally, attackers have moved past simple bad links; they now write highly persuasive emails. "
        "So, we need models that can actually read the email body and understand the intent. That's why we are "
        "comparing small generative models with lightweight encoder classifiers to see which one works best in practice."
    )

    # ----------------------------------------------------
    # Slide 3: Research Questions (Layout 3 - Two Content)
    # ----------------------------------------------------
    slide3 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide3, "Research Questions & Objectives")
    left_items = [
        ("RQ1: Edge Hardware Viability", 0, True),
        ("Can small, local language models (<= 3B parameters) reliably perform binary classification on consumer-grade hardware under a 16GB VRAM limit?", 1, False),
        ("RQ2: Integration Reliability & Aligned Bias", 0, True),
        ("How does the conversational 'helpfulness bias' of generative models affect their integration into automated defense pipelines?", 1, False)
    ]
    populate_placeholder(slide3.placeholders[1], left_items)
    
    right_items = [
        ("RQ3: Monolingual Scaling vs. Multilingual Generalization", 0, True),
        ("Does scaling up parameters on a single local language (Turkish) yield better results than using multilingual pre-trained transfer models?", 1, False),
        ("RQ4: Decision Explainability", 0, True),
        ("Can we bridge the 'black-box' gap in security models by combining visual attention maps (intuition) and causal text rationales (reasoning)?", 1, False)
    ]
    populate_placeholder(slide3.placeholders[2], right_items)
    
    set_slide_notes(slide3,
        "Based on these problems, we set out to answer four main questions. First, can we run these models on normal, "
        "consumer-grade hardware under 16 gigabytes of VRAM? Second, how does the conversational training of generative "
        "models affect their reliability in automated gateways? Third, does it make more sense to train a model just on "
        "Turkish, or do multilingual models generalize better? And fourth, how can we make these deep learning models "
        "less of a black box so security analysts can actually trust their decisions?"
    )

    # ----------------------------------------------------
    # Slide 4: Dataset Design - Academic & OLTA-TR (Merged Slide 4)
    # ----------------------------------------------------
    slide4 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide4, "Dataset Design: Benchmarks & OLTA-TR")
    left_items = [
        ("MeAJOR Academic Benchmarks", 0, True),
        ("Extracted assets from Joint Open-source Repositories.", 1, False),
        ("173,394 balanced emails (52.7% Phishing / 47.3% Clean).", 1, False),
        ("Subsets: TREC Spam Track, Nazario, Nigerian Fraud.", 1, False),
        ("OLTA-TR Turkish Dataset", 0, True),
        ("First parametric, Turkish phishing corpus (18,305 samples).", 1, False),
        ("Generated using DeepSeek-V3.1, DeepSeek-R1, GPT-oss, Gemini Flash.", 1, False),
        ("Persuasion: Mapped to Cialdini's 7 Principles.", 1, False)
    ]
    populate_placeholder(slide4.placeholders[1], left_items)
    replace_placeholder_with_image(slide4, 2, os.path.join(fig_dir, "dataset_dashboard.png"))
    
    set_slide_notes(slide4,
        "To answer these questions, we built our dataset on two main sources. First, we put together a large "
        "benchmark dataset called MeAJOR, combining clean emails and classic phishing datasets. We deliberately "
        "excluded old corporate datasets like Enron to keep it modern and unbiased, giving us around 173,000 samples. "
        "Second, to solve the lack of Turkish phishing data, we created the OLTA-TR dataset. We generated over 18,000 "
        "Turkish emails using models like DeepSeek and Gemini, structuring them around Cialdini's principles of "
        "persuasion—like urgency and authority. We then ran a strict cleanup pipeline to filter out bad formatting and duplicates."
    )

    # ----------------------------------------------------
    # Slide 5: Preprocessing & Truncation (Layout 3 + Visual)
    # ----------------------------------------------------
    slide5 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide5, "Preprocessing & Truncation Strategy")
    left_items = [
        ("Noise Reduction & Cleaning", 0, True),
        ("Removed headers (SPF, DKIM, Received-SPF) to force semantic modeling.", 1, False),
        ("Normalized links to generic URL placeholders.", 1, False),
        ("Subject Line Imputation", 0, True),
        ("22,554 empty subjects filled with a special '[NO SUBJECT]' token.", 1, False),
        ("The 'Head+Tail' Truncation Method", 0, True),
        ("Keep first 15,000 and last 15,000 characters, merging them while discarding the middle body.", 1, False),
        ("Result: Preserves critical social engineering cues while preventing VRAM overflow.", 1, False)
    ]
    populate_placeholder(slide5.placeholders[1], left_items)
    replace_placeholder_with_image(slide5, 2, os.path.join(fig_dir, "body_length_kde.png"))
    
    set_slide_notes(slide5,
        "Before training, we did some key preprocessing. We stripped out easily spoofed technical headers, forcing "
        "the models to look only at the text. If an email had no subject, we replaced it with a special placeholder. "
        "Crucially, because some emails were huge—up to 1.6 million characters—and would crash the GPU, we developed "
        "the Head-and-Tail truncation method. We keep the first 15,000 and the last 15,000 characters and cut the middle. "
        "This keeps the prompt under 30,000 characters, which easily fits in VRAM, while keeping the introduction and "
        "the sign-off where attackers usually put their pitch."
    )

    # ----------------------------------------------------
    # Slide 6: Methodology - Model Selection (Layout 3 - Two Content)
    # ----------------------------------------------------
    slide6 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide6, "Methodology: Model Selection (25 Models)")
    left_items = [
        ("Generative Paradigm (14 Models)", 0, True),
        ("Multilingual Reasoners", 1, True),
        ("Qwen2.5 (0.5B to 2B), Qwen3-0.6B, Gemma-3 (270M to 1B).", 2, False),
        ("On-Device Specialists", 1, True),
        ("SmolLM-135M, Granite-4.0-350m, Llama-3.2-1B-Instruct, Phi-3-mini.", 2, False),
        ("SSM / Hybrids & Local", 1, True),
        ("Falcon-H1-Tiny-90M, Granite-H-350M, LFM2.5-1.2B, Kumru-2B.", 2, False)
    ]
    populate_placeholder(slide6.placeholders[1], left_items)
    right_items = [
        ("Classification Paradigm (11 Models)", 0, True),
        ("Monolingual Turkish Baselines", 1, True),
        ("BERTurk (110M), DistilBERT-Turkish (68M), SindBERT-Base (126M), SindBERT-Large (357M).", 2, False),
        ("Classical Multilingual", 1, True),
        ("XLM-RoBERTa-Base (278M), mDeBERTa-v3-base (278M).", 2, False),
        ("Next-Generation Encoders", 1, True),
        ("ModernBERT-Base (149M), ModernBERT-Large (395M), mmBERT-Small (140M), mmBERT-Base (307M), TabiBERT (400M).", 2, False)
    ]
    populate_placeholder(slide6.placeholders[2], right_items)
    
    set_slide_notes(slide6,
        "We tested a total of 25 different models to get a complete picture. On the generative side, we selected 14 models, "
        "ranging from Qwen and Gemma to Llama and Phi. We also included newer State Space Models like Falcon-H1 and Liquid "
        "Models to see if their linear complexity helps, alongside Kumru, which is a Turkish-specific model. On the encoder side, "
        "we picked 11 models. This includes monolingual Turkish models like BERTurk and SindBERT, as well as multilingual models "
        "like XLM-RoBERTa and the next-generation ModernBERT and mmBERT."
    )

    # ----------------------------------------------------
    # Slide 7: Methodology - Hyperparameters (Layout 3 + Visual)
    # ----------------------------------------------------
    slide7 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide7, "Methodology: Hyperparameters & Training")
    left_items = [
        ("Generative QLoRA Settings", 0, True),
        ("Quantization: NF4 (4-bit) for models > 1.5B parameters.", 1, False),
        ("LoRA parameters: Rank (r)=16, Alpha (a)=16, Dropout=0.", 1, False),
        ("Target modules: All linear projections.", 1, False),
        ("Optimizer: 8-bit AdamW, learning rate 2e-4, 1 epoch via SFTTrainer.", 1, False),
        ("Encoder Full Fine-Tuning", 0, True),
        ("Full Weight Update of all layers (no quantization/adapters).", 1, False),
        ("Optimizer: standard AdamW, learning rate 2e-5.", 1, False),
        ("Weight decay: 0.01 to prevent overfitting.", 1, False)
    ]
    populate_placeholder(slide7.placeholders[1], left_items)
    replace_placeholder_with_image(slide7, 2, os.path.join(fig_dir, "qlora_pipeline_last.png"))
    
    set_slide_notes(slide7,
        "To make sure our test was fair, everything was run on a single RTX 4090 with 16 gigabytes of VRAM. "
        "For the generative models, since they are larger, we used QLoRA fine-tuning with 4-bit quantization for "
        "anything over 1.5 billion parameters. We targeted all linear layers and trained them for one epoch. "
        "For the encoders, since they are much smaller, we didn't need any quantization or LoRA. We simply did a "
        "full fine-tuning of all weights for one epoch with a standard classification head."
    )

    # ----------------------------------------------------
    # Slide 8: Results - Zero-Shot & Aligned Bias (Layout 3 + Visual)
    # ----------------------------------------------------
    slide8 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide8, "Results: Zero-Shot & Aligned Bias")
    left_items = [
        ("Helpfulness Alignment Bias", 0, True),
        ("Aligned LLMs prioritize conversational responses over format constraints.", 1, False),
        ("Qwen3-0.6B had 98.5% accuracy on correctly formatted outputs but failed constraints 74.1% of the time.", 1, False),
        ("Linguistic Explanation Bias", 0, True),
        ("Global models (Llama, Qwen) often responded in English when prompted in Turkish.", 1, False),
        ("Kumru-2B was stable in its native Turkish domain (almost 0 errors) but rose to 30% formatting errors on the Mixed set.", 1, False),
        ("Operational Risk: Verbose answers crash automated gateway parsers.", 1, False)
    ]
    populate_placeholder(slide8.placeholders[1], left_items)
    replace_placeholder_with_image(slide8, 2, os.path.join(fig_dir, "format_errors.png"))
    
    set_slide_notes(slide8,
        "Our first major finding was in the zero-shot tests. Aligned generative models have a strong 'helpfulness bias'—they "
        "want to explain their answers instead of just outputting a single 0 or 1 as requested. For example, Qwen3 was highly "
        "accurate when it followed the format, but it failed the format constraint 74% of the time, which would break an "
        "automated system. We also noticed language drift, where models asked to reply in Turkish would reply in English. "
        "Kumru, the Turkish model, worked great on Turkish but struggled on English-dominant datasets."
    )

    # ----------------------------------------------------
    # Slide 9: Results - LoRA Fine-Tuning (Layout 3 + Visual)
    # ----------------------------------------------------
    slide9 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide9, "Results: LoRA Capacity & SSM Failures")
    left_items = [
        ("Floor & Ceiling of Capacity", 0, True),
        ("SmolLM-135M reached a 96.5% F1-score using only 0.24 GB VRAM post-training, proving feasibility for edge filters.", 1, False),
        ("TinyLlama-1.1B reached the performance ceiling at 98.9% F1 (2.00 GB VRAM).", 1, False),
        ("Larger models (>1.5B) yielded minimal F1 improvements.", 1, False),
        ("The SSM/Hybrid Adaptability Failure", 0, True),
        ("Standard LoRA disrupted recurrent memory states of Mamba and Liquid architectures.", 1, False),
        ("Falcon-H1-Tiny-90M formatting errors rose from 32% to 75% post-training.", 1, False)
    ]
    populate_placeholder(slide9.placeholders[1], left_items)
    replace_placeholder_with_image(slide9, 2, os.path.join(fig_dir, "vram_distribution.png"))
    
    set_slide_notes(slide9,
        "When we fine-tuned the generative models, we saw clear limits. SmolLM-135M showed that edge deployment is "
        "totally possible, getting a 96.5% F1-score on a tiny VRAM footprint of just 0.24 gigabytes. TinyLlama hit the "
        "performance ceiling at 98.9% F1-score. Scaling to larger models didn't give us much better results but cost "
        "a lot more VRAM. Also, we had a major failure with State Space Models like Mamba and Liquid Models. Standard LoRA, "
        "which is made for Transformers, disrupted their internal memory states, causing their formatting errors to jump "
        "significantly after training."
    )

    # ----------------------------------------------------
    # Slide 10: Results - Encoder-Only Paradigm (Layout 3 + Visual)
    # ----------------------------------------------------
    slide10 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide10, "Results: Encoder-Only Superiority")
    left_items = [
        ("Zero Formatting Errors", 0, True),
        ("All 11 encoders achieved exactly 0 formatting errors by design.", 1, False),
        ("Top Performer: mmBERT-base (307M)", 0, True),
        ("Reached study-wide peak F1-score of 99.49% on the Mixed set and 99.33% on the Turkish set, using only 1.17 GB VRAM.", 1, False),
        ("Edge Performance: DistilBERT-Turkish (68M)", 0, True),
        ("Processed Turkish set in 9.1 seconds (3.17 ms per email)—120x faster than equivalent decoders.", 1, False),
        ("Overfitting Paradox: Scaling monolingual Turkish models (SindBERT-Large) caused a performance drop due to lexical memorization.", 1, False)
    ]
    populate_placeholder(slide10.placeholders[1], left_items)
    replace_placeholder_with_image(slide10, 2, os.path.join(fig_dir, "latency_vs_f1.png"))
    
    set_slide_notes(slide10,
        "In contrast, the encoder-only models were far superior. First, they had exactly zero formatting errors because "
        "they use a classification head. Our top performer was mmBERT-base, which achieved the highest F1-score in the entire "
        "study at 99.49%, using only 1.17 gigabytes of VRAM. For edge deployment, DistilBERT-Turkish was incredibly fast, "
        "processing the entire Turkish test set in just 9 seconds—that's over 120 times faster than the generative models. "
        "Finally, we saw that scaling up monolingual models like SindBERT-Large actually hurt performance due to overfitting "
        "on specific Turkish words, whereas multilingual pretraining in mmBERT was much more stable."
    )

    # ----------------------------------------------------
    # Slide 11: Quantitative Comparison Table (Layout 1)
    # ----------------------------------------------------
    slide11 = prs.slides.add_slide(prs.slide_layouts[1])
    set_slide_title(slide11, "Quantitative Comparison of Best Models")
    
    left_t = Inches(0.5)
    top_t = Inches(1.6)
    width_t = Inches(12.33)
    height_t = Inches(4.5)
    
    table_shape = slide11.shapes.add_table(7, 7, left_t, top_t, width_t, height_t)
    table = table_shape.table
    
    # Set custom column widths
    table.columns[0].width = Inches(2.2) # Model
    table.columns[1].width = Inches(1.8) # Paradigm
    table.columns[2].width = Inches(1.2) # Params
    table.columns[3].width = Inches(1.5) # F1 (Turkish)
    table.columns[4].width = Inches(1.5) # F1 (Mixed)
    table.columns[5].width = Inches(1.5) # VRAM (GB)
    table.columns[6].width = Inches(2.6) # Format Errors (TR / Mix)
    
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
                
    set_slide_notes(slide11,
        "This table gives a clear side-by-side comparison of the best models. You can see that the encoders, "
        "highlighted in grey, dominate the performance metrics. They have the highest F1-scores, use very little VRAM, "
        "and have zero formatting errors. On the other hand, the generative decoders are much larger, use more VRAM, "
        "and struggle with formatting—for example, TinyLlama and Kumru had over 4,000 formatting errors on the Mixed dataset. "
        "This table makes it very clear why encoders are the better choice for local security gateways."
    )

    # ----------------------------------------------------
    # Slide 12: Qualitative Analysis & Persuasion (Layout 3 - Two Content)
    # ----------------------------------------------------
    slide12 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide12, "Qualitative Error Analysis: Social Engineering")
    left_items = [
        ("The Urgency Trap", 0, True),
        ("Sub-billion causal models failed to distinguish legitimate IT alerts from urgent phishing warnings.", 1, False),
        ("Formal tone and grammatically perfect text in IT warnings bypassed causal predictions.", 1, False),
        ("The Authority Paradox", 0, True),
        ("Gemma and Phi showed inherent 'obedient bias'.", 1, False),
        ("Authoritative greetings ('Board of Directors urgent request') caused models to classify emails as safe (Class 0), ignoring subsequent threats.", 1, False)
    ]
    populate_placeholder(slide12.placeholders[1], left_items)
    right_items = [
        ("Bidirectional Attention Resilience", 0, True),
        ("Masked encoder models (SindBERT, ModernBERT) were highly resistant to these social engineering tricks.", 1, False),
        ("Bidirectional self-attention layers simultaneously correlate the authoritative tone with the subsequent financial transaction anomaly.", 1, False),
        ("Prevents local context manipulation that deceives left-to-right causal decoders.", 1, False)
    ]
    populate_placeholder(slide12.placeholders[2], right_items)
    
    set_slide_notes(slide12,
        "We also wanted to see how the models perform against psychological tricks. We noticed that small generative models "
        "fall into what we call the 'Urgency Trap'—they can't tell a real IT security alert apart from a fake one if the "
        "grammar is perfect. They also showed an 'Authority Paradox' where they believed authoritative greetings, like "
        "'Urgent request from the CEO,' and ignored the malicious bank link at the end. The encoder models, thanks to "
        "their bidirectional attention, were much more resilient because they analyze the entire email context at once, "
        "linking the authoritative tone to the transaction request."
    )

    # ----------------------------------------------------
    # Slide 13: Explainability - Dual-Layer XAI (DLIF) Methodology
    # ----------------------------------------------------
    slide13 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide13, "Explainability: Dual-Layer XAI (DLIF)")
    left_items13 = [
        ("Dual-Layer Interpretability Framework", 0, True),
        ("Combines mmBERT attention weights (Intuition Layer) and Llama-3.2 chain-of-thought (Reasoning Layer).", 1, False),
        ("Aims to prevent 'right for the wrong reason' errors in automated email classification.", 1, False),
        ("Turkish Character Reconstruction", 0, True),
        ("Fragment-merging pipeline prevents character split bugs (ı, ş, ğ) on visual heatmaps.", 1, False),
        ("Maps raw sub-byte tokens back to clean human-readable words.", 1, False)
    ]
    populate_placeholder(slide13.placeholders[1], left_items13)
    
    right_items13 = [
        ("Visual Intuition vs. Causal Reasoning", 0, True),
        ("Intuition: Attention maps highlight semantic anchors (e.g. urgency words).", 1, False),
        ("Reasoning: Causal decoders verbalize the step-by-step logic behind the threat decision.", 1, False),
        ("Diagnosing Shortcut Biases", 0, True),
        ("The text explanations generated by Llama-3.2 allowed us to identify the 'Link Sensitivity' shortcut bias.", 1, False),
        ("Mitigates black-box risks, making decisions auditable for security analysts.", 1, False)
    ]
    populate_placeholder(slide13.placeholders[2], right_items13)
    
    set_slide_notes(slide13,
        "To address the 'black-box' nature of deep learning, we built the Dual-Layer Interpretability Framework. "
        "We combine the visual attention of mmBERT as an 'Intuition Layer' with the text explanations of Llama-3.2 as a 'Reasoning Layer'. "
        "This prevents 'right for the wrong reason' errors. We also fixed a tokenizer issue that was splitting Turkish characters, "
        "ensuring clean visualizations. Next, we will look at how this works in practice with two concrete examples."
    )

    # ----------------------------------------------------
    # Slide 14: DLIF Qualitative Examples (Safe vs. Phishing) - Full Width
    # ----------------------------------------------------
    slide14 = prs.slides.add_slide(prs.slide_layouts[1])
    set_slide_title(slide14, "DLIF Qualitative Examples: Safe vs. Phishing")
    
    # Remove default body placeholders in Layout 1
    for ph in list(slide14.placeholders):
        if ph.placeholder_format.idx != 0:
            sp = ph.element
            sp.getparent().remove(sp)
            
    # Add the two images side-by-side at a large scale
    img1_path = os.path.join(fig_dir, "phishing_interpretability_final_1.png")
    img2_path = os.path.join(fig_dir, "phishing_interpretability_final_2.png")
    
    if os.path.exists(img1_path) and os.path.exists(img2_path):
        left1 = Inches(0.5)
        left2 = Inches(6.9)
        top_img = Inches(1.6)
        width_img = Inches(5.9)
        
        slide14.shapes.add_picture(img1_path, left1, top_img, width=width_img)
        slide14.shapes.add_picture(img2_path, left2, top_img, width=width_img)
    else:
        print("Warning: One of the interpretability images was missing.")
        
    set_slide_notes(slide14,
        "On this slide, you can see two real-world examples from our framework. On the left is a safe email, where mmBERT "
        "highlights standard academic greetings and the METU domain, while Llama explains in Turkish that it is a safe event invite. "
        "On the right is a phishing email. Here, mmBERT flags urgency triggers like 'dondurulacaktır' and the external link, "
        "while Llama points out the credential theft attempt. Placing these side-by-side clearly demonstrates how the model "
        "distinguishes intent."
    )

    # ----------------------------------------------------
    # Slide 15: Conclusions, Limitations & Future Work (Merged Slide 15 - Layout 3)
    # ----------------------------------------------------
    slide15 = prs.slides.add_slide(prs.slide_layouts[3])
    set_slide_title(slide15, "Conclusions, Limitations & Future Work")
    left_items = [
        ("Conclusions & Contributions", 0, True),
        ("Encoders (<500M) represent the optimal edge choice, beating decoders in accuracy, speed, and format safety.", 1, False),
        ("Phishing is an intent task; multilingual training (mmBERT) provides greater stability than monolingual scaling.", 1, False),
        ("Key Contributions: 25-model benchmark, OLTA-TR persuasion corpus, DLIF pipeline.", 1, False),
        ("Evaluation Limitations", 0, True),
        ("Windows restricted training to standard SFTTrainer, lacking Linux-exclusive Unsloth optimizations.", 1, False),
        ("GPU constrained to single 16GB VRAM, limiting models to <= 4B parameters.", 1, False)
    ]
    populate_placeholder(slide15.placeholders[1], left_items)
    
    right_items = [
        ("Future Research Directions", 0, True),
        ("Multimodal Phishing Detection", 1, True),
        ("Integrate lightweight vision-language models to detect visual phishing vectors like QR codes (Quishing) and PDF macros.", 2, False),
        ("Ultra-Quantized Architectures", 1, True),
        ("Evaluate ternary and 1-bit models (BitNet b1.58, Bonsai 8B) on dedicated NPUs to bridge the generative speed gap.", 2, False),
        ("Green AI Metrics", 1, True),
        ("Measure physical power consumption (Watts) for edge deployments to evaluate hardware sustainability.", 2, False)
    ]
    populate_placeholder(slide15.placeholders[2], right_items)
    
    set_slide_notes(slide15,
        "To wrap up, our main conclusion is that fine-tuned encoders under 500 million parameters are the best choice for "
        "edge security. We've contributed a new Turkish dataset, OLTA-TR, and our dual-layer explanation tool. Our main "
        "limitations were training on Windows, which prevented us from using speed-up libraries like Unsloth, and having "
        "a single 16 gigabyte GPU. In the future, we want to look at multimodal phishing—like QR code scans—using lightweight "
        "vision models, test 1-bit models on dedicated NPUs, and measure the physical power usage of these models for green computing."
    )

    # ----------------------------------------------------
    # Slide 16: Thank You & Q&A (Layout 0) - Manually Styled
    # ----------------------------------------------------
    slide16 = prs.slides.add_slide(prs.slide_layouts[0])
    
    # Delete default placeholders
    for ph in list(slide16.placeholders):
        sp = ph.element
        sp.getparent().remove(sp)
        
    # Custom Title box
    t_box = slide16.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(11.83), Inches(1.5))
    tf_t16 = t_box.text_frame
    tf_t16.word_wrap = True
    tf_t16.margin_top = Inches(0)
    tf_t16.margin_bottom = Inches(0)
    tf_t16.margin_left = Inches(0)
    tf_t16.margin_right = Inches(0)
    
    p_t16 = tf_t16.paragraphs[0]
    p_t16.text = "Thank You for Your Time!"
    p_t16.font.name = 'Segoe UI'
    p_t16.font.size = Pt(36)
    p_t16.font.bold = True
    p_t16.font.color.rgb = dark_title_color
    p_t16.alignment = PP_ALIGN.LEFT
    
    # Custom Subtitle box
    s_box = slide16.shapes.add_textbox(Inches(0.75), Inches(3.2), Inches(11.83), Inches(2.5))
    tf_s16 = s_box.text_frame
    tf_s16.word_wrap = True
    tf_s16.margin_top = Inches(0)
    tf_s16.margin_bottom = Inches(0)
    tf_s16.margin_left = Inches(0)
    tf_s16.margin_right = Inches(0)
    
    qa_lines = [
        ("Questions & Comments?", True, 20, Pt(12)),
        ("Candidate: Nesil Bor | nesil.bor@metu.edu.tr", False, 13, Pt(4)),
        ("Cyber Security Program | METU", False, 13, Pt(0))
    ]
    for i, (text, bold, size, space) in enumerate(qa_lines):
        if i == 0:
            p = tf_s16.paragraphs[0]
        else:
            p = tf_s16.add_paragraph()
        p.text = text
        p.font.name = 'Segoe UI'
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = dark_text_color
        p.alignment = PP_ALIGN.LEFT
        p.space_after = space
        
    set_slide_notes(slide16,
        "Thank you very much for your time and for listening to my presentation today. I want to thank my advisor, "
        "Dr. Aybar Can Acar, and the jury members for their guidance. I'm now open to any questions or comments you might have."
    )

    # Save presentation
    prs.save("thesis_presentation.pptx")
    print("Templated presentation saved successfully as thesis_presentation.pptx!")

if __name__ == "__main__":
    main()
