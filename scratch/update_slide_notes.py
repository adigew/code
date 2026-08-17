import os
from pptx import Presentation

def main():
    pptx_path = "thesis_presentation.pptx"
    if not os.path.exists(pptx_path):
        print("Presentation not found.")
        return
        
    prs = Presentation(pptx_path)
    
    # Slide 13 (index 12): Explainability - Dual-Layer XAI (DLIF) Methodology
    slide13 = prs.slides[12]
    notes_13 = (
        "To address the 'black-box' nature of deep learning, we built the Dual-Layer Interpretability Framework. "
        "We combine the visual attention of mmBERT as an 'Intuition Layer' with the text explanations of Llama-3.2 as a 'Reasoning Layer'. "
        "This prevents 'right for the wrong reason' errors. We also fixed a tokenizer issue that was splitting Turkish characters, "
        "ensuring clean visualizations. Next, we will look at how this works in practice with two concrete examples."
    )
    slide13.notes_slide.notes_text_frame.text = notes_13
    print("Updated Slide 13 notes.")
    
    # Slide 14 (index 13): DLIF Qualitative Examples: Safe vs. Phishing
    slide14 = prs.slides[13]
    notes_14 = (
        "On this slide, we see two real-world examples from our framework, illustrating how the models make decisions. "
        "First, let's understand what these heatmaps show. These matrices represent the self-attention weights from the final layer of our mmBERT model. "
        "The darker or more intense the color in a cell, the higher the attention weight. This means the model is paying more attention to that specific "
        "word or relationship when classifying the email. "
        "On the left side, we have a Safe Case. If you look at the heatmap, the highest attention—the darkest cells—are on standard academic greetings like "
        "'Sayın Prof. Dr.' and normal institutional terms. This shows that the model is processing a standard communication pattern. "
        "Our reasoning model, Llama-3.2, looks at this context and explains that the email is a routine administrative meeting notice with no suspicious requests or urgency. "
        "On the right side, we have the Phishing Case. Here, the attention map changes dramatically. The dark colors are heavily concentrated on threat indicators. "
        "Specifically, it highlights urgency triggers like 'dondurulacaktır'—meaning 'will be frozen'—and 'ivedilikle'—meaning 'urgently'—along with the external link prompt. "
        "By highlighting these specific words, the model proves it isn't guessing; it is focusing exactly on the psychological manipulation. "
        "Llama then acts as our reasoning layer, reading this output and verbalizing that this combination of urgency and credential harvesting links is a clear phishing attack. "
        "This dual-layer approach allows security analysts to verify the model's decision instantly. They can see the raw visual focus in the heatmap and read "
        "the natural language explanation from Llama, making the entire process transparent."
    )
    slide14.notes_slide.notes_text_frame.text = notes_14
    print("Updated Slide 14 notes.")
    
    prs.save(pptx_path)
    print("Successfully saved thesis_presentation.pptx with updated notes!")

if __name__ == "__main__":
    main()
