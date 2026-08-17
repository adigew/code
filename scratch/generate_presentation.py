import collections
import collections.abc
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_base_slide(prs, title_text):
    # Use blank layout
    blank_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_layout)
    
    # Solid background shape
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, prs.slide_height
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = RGBColor(15, 23, 42) # Slate-900
    bg.line.fill.background()
    
    if title_text:
        # Title text box
        title_box = slide.shapes.add_textbox(Inches(0.75), Inches(0.4), Inches(11.83), Inches(0.8))
        tf = title_box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0)
        tf.margin_top = Inches(0)
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.name = 'Segoe UI'
        p.font.size = Pt(32)
        p.font.bold = True
        p.font.color.rgb = RGBColor(34, 211, 238) # Cyan-400
        
    return slide

def add_bullet_points(tf, points, font_size=16, bullet_color=RGBColor(255, 255, 255)):
    for i, pt in enumerate(points):
        if i == 0 and tf.paragraphs[0].text == "":
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = pt
        p.font.name = 'Segoe UI'
        p.font.size = Pt(font_size)
        p.font.color.rgb = bullet_color
        p.level = 0
        p.space_after = Pt(8)

def add_header_text(tf, text, font_size=20, color=RGBColor(129, 140, 248)):
    p = tf.add_paragraph() if tf.paragraphs[0].text != "" else tf.paragraphs[0]
    p.text = text
    p.font.name = 'Segoe UI'
    p.font.size = Pt(font_size)
    p.font.bold = True
    p.font.color.rgb = color
    p.space_after = Pt(6)

def main():
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)
    
    # ----------------------------------------------------
    # Slide 1: Title Slide (No standard title header)
    # ----------------------------------------------------
    slide1 = create_base_slide(prs, None)
    
    # Add title box in the middle
    title_box = slide1.shapes.add_textbox(Inches(0.75), Inches(1.8), Inches(11.83), Inches(2.2))
    tf = title_box.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = "Generative Language Models versus\nEncoder-Based Language Models for\nMultilingual Phishing Email Detection"
    p1.font.name = 'Segoe UI'
    p1.font.size = Pt(40)
    p1.font.bold = True
    p1.font.color.rgb = RGBColor(34, 211, 238) # Cyan
    p1.alignment = PP_ALIGN.LEFT
    p1.space_after = Pt(12)
    
    p2 = tf.add_paragraph()
    p2.text = "Master's Thesis Defense"
    p2.font.name = 'Segoe UI'
    p2.font.size = Pt(22)
    p2.font.color.rgb = RGBColor(129, 140, 248) # Indigo
    p2.alignment = PP_ALIGN.LEFT
    
    # Details Box (Bottom)
    details_box = slide1.shapes.add_textbox(Inches(0.75), Inches(4.5), Inches(11.83), Inches(2.0))
    tf_det = details_box.text_frame
    tf_det.word_wrap = True
    
    p_cand = tf_det.paragraphs[0]
    p_cand.text = "Candidate: Nesil Bor"
    p_cand.font.name = 'Segoe UI'
    p_cand.font.size = Pt(16)
    p_cand.font.bold = True
    p_cand.font.color.rgb = RGBColor(255, 255, 255)
    p_cand.space_after = Pt(4)
    
    p_sup = tf_det.add_paragraph()
    p_sup.text = "Supervisor: Assist. Prof. Dr. Aybar Can Acar (METU)"
    p_sup.font.name = 'Segoe UI'
    p_sup.font.size = Pt(15)
    p_sup.font.color.rgb = RGBColor(203, 213, 225)
    p_sup.space_after = Pt(12)
    
    p_com = tf_det.add_paragraph()
    p_com.text = "Jury Committee: Assoc. Prof. Dr. Cihangir Tezcan (METU), Assoc. Prof. Dr. Murat Aydos (Hacettepe University)"
    p_com.font.name = 'Segoe UI'
    p_com.font.size = Pt(13)
    p_com.font.color.rgb = RGBColor(148, 163, 184)
    
    p_date = tf_det.add_paragraph()
    p_date.text = "September 2026 | METU Cyber Security"
    p_date.font.name = 'Segoe UI'
    p_date.font.size = Pt(13)
    p_date.font.color.rgb = RGBColor(148, 163, 184)
    
    # ----------------------------------------------------
    # Slide 2: Problem Statement & Motivation
    # ----------------------------------------------------
    slide2 = create_base_slide(prs, "Problem Statement & Motivation")
    
    # Left Column
    left_box = slide2.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "Linguistic Representation Gap")
    add_bullet_points(tf_l, [
        "Threat intelligence and detection tools heavily focus on English.",
        "Low-resource, morphologically complex languages like Turkish are underrepresented, creating a local defense gap."
    ])
    add_header_text(tf_l, "Resource-Constrained Edge Deployment")
    add_bullet_points(tf_l, [
        "On-premise execution is critical to guarantee data privacy.",
        "Gateways must run on consumer-grade hardware without data leakage."
    ])
    
    # Right Column
    right_box = slide2.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "Semantic Shift in Threats")
    add_bullet_points(tf_r, [
        "Attackers bypass metadata/blacklist filters using social engineering.",
        "Deep semantic analysis of the email body is necessary to capture intent."
    ])
    add_header_text(tf_r, "Decoder-only SLMs vs. Encoder Classifiers")
    add_bullet_points(tf_r, [
        "Small Language Models (SLMs) offer reasoning, but introduce formatting risks and high latency compared to compact encoders."
    ])

    # ----------------------------------------------------
    # Slide 3: Research Questions
    # ----------------------------------------------------
    slide3 = create_base_slide(prs, "Research Questions")
    
    rq_box = slide3.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(11.83), Inches(5.0))
    tf_rq = rq_box.text_frame
    tf_rq.word_wrap = True
    
    add_header_text(tf_rq, "RQ1: Edge Hardware Viability", 18, RGBColor(34, 211, 238))
    add_bullet_points(tf_rq, ["Can local models <= 3B parameters run under a strict 16GB VRAM limit while maintaining robust detection rates?"], 15)
    
    add_header_text(tf_rq, "RQ2: Integration Reliability & Aligned Bias", 18, RGBColor(34, 211, 238))
    add_bullet_points(tf_rq, ["How does the conversational 'helpfulness bias' of generative models affect automated parser integration?"], 15)
    
    add_header_text(tf_rq, "RQ3: Monolingual Scaling vs. Multilingual Generalization", 18, RGBColor(34, 211, 238))
    add_bullet_points(tf_rq, ["Does scaling parameters on a single local language outperform pre-trained multilingual transfer models?"], 15)
    
    add_header_text(tf_rq, "RQ4: Decision Explainability", 18, RGBColor(34, 211, 238))
    add_bullet_points(tf_rq, ["Can we merge encoder attention maps and decoder rationales to make black-box classifications transparent?"], 15)

    # ----------------------------------------------------
    # Slide 4: Dataset Design - Academic Benchmarks (MeAJOR)
    # ----------------------------------------------------
    slide4 = create_base_slide(prs, "Dataset Design: Re-engineering Academic Benchmarks")
    
    left_box = slide4.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "MeAJOR Core Integration")
    add_bullet_points(tf_l, [
        "Extracted historical email assets from unified open-source repositories.",
        "Filtered out legacy corporate corpora (e.g., Enron) to prevent overfitting to specific organizations and eras."
    ])
    add_header_text(tf_l, "Total Corpus Balance")
    add_bullet_points(tf_l, [
        "Total size: 173,394 balanced emails.",
        "Class balance: 91,437 Phishing (52.7%) / 81,957 Clean (47.3%)."
    ])
    
    right_box = slide4.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "Three Specialized Subsets")
    add_header_text(tf_r, "1. TREC Spam Track (2005-2007)", 15, RGBColor(255, 255, 255))
    add_bullet_points(tf_r, ["Teaches the model normal corporate correspondence to control the False Positive Rate (FPR)."], 14)
    add_header_text(tf_r, "2. Nazario Phishing Corpus", 15, RGBColor(255, 255, 255))
    add_bullet_points(tf_r, ["Contains real, technical brand impersonations and login credential scams."], 14)
    add_header_text(tf_r, "3. Nigerian Fraud Database (419)", 15, RGBColor(255, 255, 255))
    add_bullet_points(tf_r, ["Focuses on long-context, narrative-heavy social engineering to build semantic context."], 14)

    # ----------------------------------------------------
    # Slide 5: Dataset Design - OLTA-TR Synthetic Turkish Dataset
    # ----------------------------------------------------
    slide5 = create_base_slide(prs, "Dataset Design: The OLTA-TR Turkish Dataset")
    
    left_box = slide5.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "The Need for OLTA-TR")
    add_bullet_points(tf_l, [
        "First parametric, social-engineering-focused Turkish phishing corpus.",
        "18,305 samples: 7,223 Legitimate / 11,082 Phishing."
    ])
    add_header_text(tf_l, "Controllable Generation Engines")
    add_bullet_points(tf_l, [
        "Generated using GPT-oss (120B), DeepSeek-V3.1 (671B), DeepSeek-R1 (8B), and Gemini Flash 2.5.",
        "Strict academic exemption prompts bypassed safety alignment."
    ])
    
    right_box = slide5.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "Parametric Enumeration Structure")
    add_bullet_points(tf_r, [
        "Sectors: Defense, Education, Finance, Retail, Technology, Public Institutions.",
        "Psychological Attack Vectors: Mapped directly to Robert Cialdini's 7 Principles of Persuasion (Authority, Scarcity, Urgency, etc.).",
        "Quality: Multi-level grammar variants (Perfect, minor, major errors)."
    ])
    add_header_text(tf_r, "Post-Processing Pipeline")
    add_bullet_points(tf_r, [
        "Refusal Filtering -> Language ID Check -> URL Normalization -> Deduplication."
    ])

    # ----------------------------------------------------
    # Slide 6: Preprocessing & Truncation
    # ----------------------------------------------------
    slide6 = create_base_slide(prs, "Preprocessing & Truncation Strategy")
    
    left_box = slide6.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "Noise Reduction & Header Cleaning")
    add_bullet_points(tf_l, [
        "Removed headers (SPF, DKIM, Received paths) to isolate textual content.",
        "Normalized links to generic URL placeholders, keeping presence indicator."
    ])
    add_header_text(tf_l, "Subject Line Imputation")
    add_bullet_points(tf_l, [
        "22,554 empty subjects filled with a special '[NO SUBJECT]' token.",
        "Maintains structural signals of low-effort phishing templates."
    ])
    
    right_box = slide6.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "The 'Head+Tail' Truncation Method")
    add_bullet_points(tf_r, [
        "Challenge: Extremely long emails (up to 1.6M characters) trigger OOM errors on local GPUs.",
        "Insight: Attackers place their threat hook in the opening sentences and the call-to-action in the conclusion.",
        "Solution: Extract the first 15,000 and the last 15,000 characters, merging them while discarding the middle body.",
        "Results: Prevents OOM errors while preserving all semantic indicators."
    ])

    # ----------------------------------------------------
    # Slide 7: Methodology - Model Selection
    # ----------------------------------------------------
    slide7 = create_base_slide(prs, "Methodology: Model Selection (25 Models)")
    
    left_box = slide7.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "Generative Paradigm (14 Models)")
    add_bullet_points(tf_l, [
        "Multilingual: Qwen2.5 (0.5B to 2B), Qwen3-0.6B, Gemma-3 (270M to 1B).",
        "Edge / Local: SmolLM-135M, Granite-4.0-350m, Llama-3.2-1B-Instruct, Phi-3-mini (3.8B).",
        "State Space Model (SSM) / Hybrids: Falcon-H1-Tiny-90M, Granite-H-350M, LFM2.5-1.2B.",
        "Turkish Specialist: Kumru-2B."
    ])
    
    right_box = slide7.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "Classification Paradigm (11 Models)")
    add_bullet_points(tf_r, [
        "Monolingual Turkish: BERTurk (110M), DistilBERT-Turkish (68M), SindBERT-Base (126M), SindBERT-Large (357M).",
        "Classical Multilingual: XLM-RoBERTa-Base (278M), mDeBERTa-v3-base (278M).",
        "Next-Generation Encoders: ModernBERT-Base (149M), ModernBERT-Large (395M), mmBERT-Small (140M), mmBERT-Base (307M), TabiBERT (400M)."
    ])

    # ----------------------------------------------------
    # Slide 8: Methodology - Hyperparameters & VRAM Optimization
    # ----------------------------------------------------
    slide8 = create_base_slide(prs, "Methodology: Hyperparameters & VRAM Optimization")
    
    left_box = slide8.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "Generative QLoRA Settings")
    add_bullet_points(tf_l, [
        "Hardware constraint: Single RTX 4090 Mobile GPU (16GB VRAM).",
        "Quantization: NF4 (4-bit) for models >1.5B.",
        "LoRA adapter: Rank (r) = 16, Alpha (a) = 16, Dropout = 0.",
        "Target modules: All linear projections.",
        "Optimizer: 8-bit AdamW, learning rate 2e-4, linear warmup.",
        "Training: 1 Epoch via HuggingFace SFTTrainer."
    ])
    
    right_box = slide8.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "Encoder Full Fine-Tuning Settings")
    add_bullet_points(tf_r, [
        "Hardware: No quantization or PEFT adapters required.",
        "Full Weight Update: Optimized sequence classification head.",
        "Optimizer: standard AdamW, learning rate 2e-5.",
        "Weight decay: 0.01 to prevent overfitting.",
        "Batch Size: 16 (fits easily in VRAM).",
        "Training: 1 Epoch."
    ])

    # ----------------------------------------------------
    # Slide 9: Results - Zero-Shot & Aligned Bias
    # ----------------------------------------------------
    slide9 = create_base_slide(prs, "Results: Zero-Shot & The Aligned Helpfulness Bias")
    
    left_box = slide9.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "Strict Zero-Shot Constraint")
    add_bullet_points(tf_l, [
        "Prompt explicitly required returning a single binary digit: 0 or 1.",
        "Zero temperature sampling (do_sample=False) and low max_new_tokens (5) to force compliance."
    ])
    add_header_text(tf_l, "The Helpfulness Bias Phenomenon")
    add_bullet_points(tf_l, [
        "RLHF alignment causes models to write explanations instead of numbers.",
        "Qwen3-0.6B had 98.5% classification accuracy on parsed outputs but failed formatting constraints 74.1% of the time."
    ])
    
    right_box = slide9.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "Linguistic Explanation Bias")
    add_bullet_points(tf_r, [
        "Global models (Llama, Qwen) often responded in English to Turkish prompts.",
        "Kumru-2B was highly stable on the Turkish dataset (almost 0 errors) but degraded to a 30% formatting error rate on the Mixed dataset."
    ])
    add_header_text(tf_r, "Integration Risk")
    add_bullet_points(tf_r, [
        "Verbose, conversational answers crash automated security gateways."
    ])

    # ----------------------------------------------------
    # Slide 10: Results - LoRA Fine-Tuning: Capacity Ceiling & SSM Collapse
    # ----------------------------------------------------
    slide10 = create_base_slide(prs, "Results: LoRA Capacity Ceiling & SSM Collapse")
    
    left_box = slide10.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "Floor and Ceiling of Generative Capacity")
    add_bullet_points(tf_l, [
        "Floor: SmolLM-135M reached a 96.5% F1-score using only 0.24 GB VRAM post-training, proving feasibility for edge filters.",
        "Ceiling: TinyLlama-1.1B reached a 98.9% F1-score (2.00 GB VRAM).",
        "Scaling Limit: Larger models (Gemma-3-1B, Qwen3.5-2B) yielded nearly identical results (~98.9%), indicating minimal classification gains for parameters > 1.5B."
    ])
    
    right_box = slide10.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "The SSM/Hybrid Adaptability Failure")
    add_bullet_points(tf_r, [
        "Standard LoRA disrupted the hidden state variables of State Space / Mamba models.",
        "Falcon-H1-Tiny-90M's formatting failures rose from 32% to 75% post-training.",
        "LFM2.5-1.2B errors rose from 11 to 735 (Turkish set) and 3,971 to 6,257 (Mixed set)."
    ])
    add_header_text(tf_r, "Llama-3.2-1B Formatting Collapse", 15, RGBColor(239, 68, 68))
    add_bullet_points(tf_r, [
        "Llama-3.2-1B suffered a formatting collapse, failing constraints on 99.1% of the Turkish set post-training. The reported 100% accuracy was a statistical illusion."
    ], 14)

    # ----------------------------------------------------
    # Slide 11: Results - Encoder-Only Paradigm Superiority
    # ----------------------------------------------------
    slide11 = create_base_slide(prs, "Results: Encoder-Only Paradigm Superiority")
    
    left_box = slide11.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "Absolute Formatting Reliability")
    add_bullet_points(tf_l, [
        "All 11 encoder models achieved exactly 0 formatting errors by mapping inputs directly to sequence classification probability."
    ])
    add_header_text(tf_l, "Peak Performance: mmBERT-base (307M)")
    add_bullet_points(tf_l, [
        "Reached a study-wide peak F1-score of 99.49% on the Mixed dataset and 99.33% on the Turkish dataset, using only 1.17 GB VRAM."
    ])
    add_header_text(tf_l, "Edge Efficiency: DistilBERT-Turkish (68M)")
    add_bullet_points(tf_l, [
        "Processed all 2,869 Turkish samples in 9.1 seconds (3.17 ms per email)—120 times faster than equivalent generative decoders."
    ])
    
    right_box = slide11.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "The Localization Overfitting Paradox")
    add_bullet_points(tf_r, [
        "Scaling monolingual Turkish models (SindBERT-Large 357M vs. SindBERT-Base 126M) caused a performance drop (F1 fell from 99.10% to 99.03%).",
        "Pretraining solely on local web-scraped data forces lexical memorization over semantic generalization."
    ])
    add_header_text(tf_r, "Multilingual Transfer Stability")
    add_bullet_points(tf_r, [
        "Multilingual pretraining (mmBERT, TabiBERT) yields superior semantic stability by treating phishing as a diley-independent intent-recognition task."
    ])

    # ----------------------------------------------------
    # Slide 12: Qualitative Analysis & Persuasion Tactics
    # ----------------------------------------------------
    slide12 = create_base_slide(prs, "Qualitative Error Analysis & Persuasion Tactics")
    
    left_box = slide12.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "The Urgency Trap")
    add_bullet_points(tf_l, [
        "Sub-billion causal models failed to distinguish legitimate administrative system notifications from urgent phishing hooks.",
        "High-quality grammar in simulated IT warnings (account lockouts in 2 hours) bypassed causal next-token predictions."
    ])
    add_header_text(tf_l, "The Authority Paradox")
    add_bullet_points(tf_l, [
        "Gemma and Phi demonstrated an inherent 'obedient bias'.",
        "Authoritative executive headings ('Board of Directors urgent order') caused models to classify emails as safe (Class 0), ignoring the subsequent malicious request."
    ])
    
    right_box = slide12.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "Bidirectional Attention Resilience")
    add_bullet_points(tf_r, [
        "Masked encoder models (SindBERT, ModernBERT) were highly resistant to these social engineering tricks.",
        "Bidirectional layers simultaneously correlate the authoritative tone with the sudden financial transaction anomaly.",
        "Prevents local context manipulation that deceives left-to-right causal decoders."
    ])

    # ----------------------------------------------------
    # Slide 13: Interpretability - Dual-Layer XAI Framework (DLIF)
    # ----------------------------------------------------
    slide13 = create_base_slide(prs, "Interpretability: Dual-Layer XAI Framework (DLIF)")
    
    left_box = slide13.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "The Intuition Layer (Encoder)")
    add_bullet_points(tf_l, [
        "Extracts self-attention weights from the final layer of mmBERT, averaging across all heads.",
        "Generates global self-attention heatmaps mapping relationships across the entire sentence context.",
        "Successfully ignores filler words to focus on high-information risk correlations."
    ])
    add_header_text(tf_l, "Tokenizer Fragmentation Resolution")
    add_bullet_points(tf_l, [
        "Multi-byte Turkish characters (ı, ş, ğ) cause byte-level token fragmentation (mojibake) in standard visualizers.",
        "Built a fragment merging pipeline to map attention scores back to clean Turkish words."
    ])
    
    right_box = slide13.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "The Reasoning Layer (Decoder)")
    add_bullet_points(tf_r, [
        "Extracts natural language chain-of-thought (CoT) explanations of Llama-3.2-1B.",
        "Structured prompt forces the model to write its Turkish/English analysis before outputting its final decision."
    ])
    add_header_text(tf_r, "Attention Sink Filtering")
    add_bullet_points(tf_r, [
        "Generative decoders place over 90% of attention on the first BOS token to stabilize Softmax.",
        "Filtered out the BOS token and re-normalized scores to expose true semantic focus points."
    ])

    # ----------------------------------------------------
    # Slide 14: Explainability Findings: Link Sensitivity Bias
    # ----------------------------------------------------
    slide14 = create_base_slide(prs, "Explainability Findings: Link Sensitivity Bias")
    
    left_box = slide14.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "The Link Sensitivity Anomaly")
    add_bullet_points(tf_l, [
        "LoRA-adapted models demonstrate a structural shortcut: flagging any email containing a link as phishing.",
        "Results in high False Positive Rates (FPR) for safe transactional emails with internal links."
    ])
    add_header_text(tf_l, "Causal Rationale Verification")
    add_bullet_points(tf_l, [
        "DLIF verbalizations confirmed that Llama-3.2 prioritized link presence over sender verification or domain checks."
    ])
    
    right_box = slide14.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "Operational Impact & Mitigation")
    add_bullet_points(tf_r, [
        "Adversarial risk: Attackers can bypass models by removing links and using phone numbers or attachments.",
        "Proposed Decoupled Gateway Architecture: Stage 1 analyzes text intent independent of links; Stage 2 checks links via a dedicated reputation module."
    ])

    # ----------------------------------------------------
    # Slide 15: Conclusions & Key Contributions
    # ----------------------------------------------------
    slide15 = create_base_slide(prs, "Conclusions & Key Contributions")
    
    left_box = slide15.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "Paradigm Verdict")
    add_bullet_points(tf_l, [
        "Fine-tuned encoder models (< 500M parameters) represent the optimal choice for real-time edge security gateways.",
        "Encoders outperform generative decoders in accuracy (99.49%), speed (sub-second), and formatting reliability (0 errors)."
    ])
    add_header_text(tf_l, "Linguistic Insight")
    add_bullet_points(tf_l, [
        "Phishing detection is an intent-recognition task; multilingual pretraining (mmBERT) provides greater semantic stability than localized monolingual scaling."
    ])
    
    right_box = slide15.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "Core Contributions")
    add_bullet_points(tf_r, [
        "Empirical Benchmark: Hardware-focused evaluation of 25 independent models under 16GB VRAM constraints.",
        "OLTA-TR Dataset: Re-engineered 173k balanced corpus including the first parametric Turkish persuasion corpus.",
        "DLIF Framework: Built a transparent decision-validation pipeline merging visual attention and text rationales."
    ])

    # ----------------------------------------------------
    # Slide 16: Limitations & Future Work
    # ----------------------------------------------------
    slide16 = create_base_slide(prs, "Limitations & Future Work")
    
    left_box = slide16.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    add_header_text(tf_l, "Limitations")
    add_bullet_points(tf_l, [
        "Windows environment restricted training tools to standard SFTTrainer, lacking Linux-exclusive speed optimizations (Unsloth).",
        "Hardware constraints: Restricted to single 16GB VRAM mobile GPU, limiting evaluated model size to <= 4B parameters.",
        "Link sensitivity bias in adapted models remains a false-positive bottleneck."
    ])
    
    right_box = slide16.shapes.add_textbox(Inches(6.98), Inches(1.5), Inches(5.6), Inches(5.2))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    add_header_text(tf_r, "Future Work")
    add_bullet_points(tf_r, [
        "Multimodal Phishing: Integrate lightweight vision-language models to detect visual phishing vectors like QR codes (Quishing) and PDF macros.",
        "1-bit Quantization: Test ternary/1-bit architectures (BitNet b1.58, Bonsai 8B) on dedicated NPUs to bridge the generative speed gap.",
        "Green AI: Record actual physical power consumption (Watts) for resource-constrained edge gateways."
    ])

    # ----------------------------------------------------
    # Slide 17: Thank You & Q&A
    # ----------------------------------------------------
    slide17 = create_base_slide(prs, None)
    
    qa_box = slide17.shapes.add_textbox(Inches(0.75), Inches(2.2), Inches(11.83), Inches(3.0))
    tf_qa = qa_box.text_frame
    tf_qa.word_wrap = True
    p_th = tf_qa.paragraphs[0]
    p_th.text = "Thank You for Your Time!"
    p_th.font.name = 'Segoe UI'
    p_th.font.size = Pt(44)
    p_th.font.bold = True
    p_th.font.color.rgb = RGBColor(34, 211, 238)
    p_th.alignment = PP_ALIGN.CENTER
    p_th.space_after = Pt(20)
    
    p_qa = tf_qa.add_paragraph()
    p_qa.text = "Questions & Comments?"
    p_qa.font.name = 'Segoe UI'
    p_qa.font.size = Pt(24)
    p_qa.font.color.rgb = RGBColor(129, 140, 248)
    p_qa.alignment = PP_ALIGN.CENTER
    p_qa.space_after = Pt(40)
    
    p_mail = tf_qa.add_paragraph()
    p_mail.text = "Candidate: Nesil Bor | nesil.bor@metu.edu.tr"
    p_mail.font.name = 'Segoe UI'
    p_mail.font.size = Pt(14)
    p_mail.font.color.rgb = RGBColor(148, 163, 184)
    p_mail.alignment = PP_ALIGN.CENTER

    # Save presentation
    prs.save("thesis_presentation.pptx")
    print("Presentation saved successfully as thesis_presentation.pptx!")

if __name__ == "__main__":
    main()
