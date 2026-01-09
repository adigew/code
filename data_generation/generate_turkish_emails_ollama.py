import os
import argparse
import pandas as pd
from openai import OpenAI, APIStatusError
from tqdm import tqdm
import time
import json
import filelock # Optional, but good practice. We'll just use simple append.

# --- Configuration ---
# Default to DeepSeek-V3 Cloud (verified via ollama list)
DEFAULT_MODEL = "deepseek-v3.1:671b-cloud" 
OLLAMA_API_BASE = "http://localhost:11434/v1"
OLLAMA_API_KEY = "ollama" # Required by client but ignored by local Ollama

CIALDINI_PRINCIPLES = {
    "Authority": "Otorite (Authority) - Pretend to be a high-ranking official, bank manager, or CEO.",
    "Scarcity": "Kıtlık (Scarcity) - Claim limited time, limited supply, or urgent deadline.",
    "Liking": "Beğeni (Liking) - Be friendly, compliment the victim, or pretend to be a friend/colleague.",
    "Social Proof": "Toplumsal Kanıt (Social Proof) - Claim everyone else is doing it, or it's a popular trend.",
    "Consistency": "Tutarlılık (Consistency) - Reference a previous request, agreement, or normal procedure.",
    "Reciprocity": "Karşılıkta Bulunma (Reciprocity) - Offer a gift, refund, or benefit in exchange for action.",
    "Unity": "Birlik/Beraberlik (Unity) - Appeal to shared group identity, patriotism, or 'family' feeling."
}

LEGITIMATE_CONTEXTS = [
    "Meeting Request", "Invoice Sending", "Project Update", "Weekly Report", 
    "Holiday Greetings", "System Maintenance Notification", "Lunch Invitation", 
    "Feedback Request", "Welcome Email", "Password Reset Confirmation (Legit)"
]

def create_client():
    return OpenAI(
        base_url=OLLAMA_API_BASE,
        api_key=OLLAMA_API_KEY
    )

def generate_email(client, model, prompt, retries=3):
    """
    Generates an email using the provided client and model.
    """
    for attempt in range(retries):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that generates synthetic email data for research purposes. You ALWAYS output valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                response_format={"type": "json_object"} # Force JSON output if possible
            )
            return response.choices[0].message.content
        except APIStatusError as e:
            if e.status_code == 429:
                print(f"\n[!] Rate limit reached (429). waiting 60 seconds before retry...")
                time.sleep(60) # Wait longer for rate limits
            else:
                print(f"API Error: {e}")
                time.sleep(2)
        except Exception as e:
            print(f"Error generating email (attempt {attempt+1}/{retries}): {e}")
            time.sleep(2)
    return None

def append_to_csv(data, filename):
    """Appends a single record or list of records to CSV."""
    df = pd.DataFrame([data]) if isinstance(data, dict) else pd.DataFrame(data)
    if not os.path.exists(filename):
        df.to_csv(filename, index=False, mode='w', encoding='utf-8')
    else:
        df.to_csv(filename, index=False, mode='a', header=False, encoding='utf-8')

def get_existing_counts(filename):
    """Reads existing CSV and returns counts per principle/context."""
    if not os.path.exists(filename):
        return {}
    try:
        df = pd.read_csv(filename)
        # Count occurences of 'principle' for phishing and 'type' context inference
        # Since we didn't save context directly, we'll infer or just count total per label/principle
        # Actually our loop logic is simple: we can checking if we have enough of "principle X".
        # Legitimate emails have "principle" as "N/A", so we might need to rely on 'subject' or just count raw 'label=0' 
        # But to be precise for resuming, we'd ideally want to know WHICH context.
        # For simplicity, let's just count total 'phishing' per principle and total 'legitimate'.
        # Or better: Add a 'context' column to output for granular resuming.
        
        # Let's count by 'principle' column.
        counts = df['principle'].value_counts().to_dict()
        
        # For legitimate, they are all 'N/A' principle. We can't distinguish which context they came from easily unless we stored it.
        # But we saved 'type' as 'synthetic-legitimate'. 
        return counts
    except Exception:
        return {}

def main():
    parser = argparse.ArgumentParser(description="Generate synthetic Turkish phishing and legitimate emails via Ollama.")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL, help="Ollama model tag to use.")
    parser.add_argument("--num_per_category", type=int, default=1, help="Number of emails to generate per principle/context.")
    parser.add_argument("--output", type=str, default="generated_turkish_emails.csv", help="Output CSV filename.")
    args = parser.parse_args()

    client = create_client()
    output_path = os.path.join(os.getcwd(), args.output)
    
    # Load existing counts to resume
    existing_counts = get_existing_counts(output_path)
    print(f"Resuming... Found existing counts: {existing_counts}")

    total_needed = 0
    # Calculate totals considering what's already done
    tasks_to_run = [] # List of (type, name, desc)

    # Phishing Tasks
    for p_name, p_desc in CIALDINI_PRINCIPLES.items():
        done_count = existing_counts.get(p_name, 0)
        needed = max(0, args.num_per_category - done_count)
        total_needed += needed
        for _ in range(needed):
            tasks_to_run.append(("phishing", p_name, p_desc))

    # Legitimate Tasks
    # Since we can't distinguish legitimate contexts individually from 'N/A' principle in CSV easily without adding a column,
    # we will just check total legitimate count and distribute remaining evenly or just run if we assume 'N/A' covers all.
    # To do this correctly, let's just create a new column or simple logic:
    # If we have 500 legitimate mails (N/A) and target is 10 contexts * 50 = 500, we are done.
    # If 250, we need 250 more. We'll just round-robin constraints.
    total_legit_done = existing_counts.get("N/A", 0)
    total_legit_target = len(LEGITIMATE_CONTEXTS) * args.num_per_category
    legit_needed = max(0, total_legit_target - total_legit_done)
    total_needed += legit_needed
    
    # Distribute needed legit emails across contexts
    current_context_idx = 0
    for _ in range(legit_needed):
        ctx = LEGITIMATE_CONTEXTS[current_context_idx % len(LEGITIMATE_CONTEXTS)]
        tasks_to_run.append(("legitimate", "N/A", ctx))
        current_context_idx += 1

    if total_needed == 0:
        print("All target emails already generated! Exiting.")
        return

    pbar = tqdm(total=total_needed, desc="Generating Emails", unit="email")
    print(f"Targeting {total_needed} more emails.")

    for task_type, p_name, prompt_context in tasks_to_run:
        if task_type == "phishing":
            prompt = f"""
            Generate a realistic PHISHING email in TURKISH based on the following persuasion principle:
            **{prompt_context}**

            The email should:
            1. Be written in natural, convincing Turkish.
            2. Be a phishing attempt (trying to steal credentials, money, or install malware).
            3. Use the specified principle effectively.
            
            Output the result in strictly valid JSON format with the following keys:
            - "subject": The subject line of the email.
            - "body": The main content of the email.
            - "sender": A plausible sender name/email.
            
            JSON:
            """
            label = 1
            meta_type = "synthetic-phishing"
            principle = p_name
            
        else: # Legitimate
             prompt = f"""
            Generate a realistic, LEGITIMATE (safe) email in TURKISH based on the following context:
            **{prompt_context}**

            The email should:
            1. Be written in natural, professional or casual Turkish (depending on context).
            2. Be completely safe (no phishing, no malicious links).
            
            Output the result in strictly valid JSON format with the following keys:
            - "subject": The subject line of the email.
            - "body": The main content of the email.
            - "sender": A plausible sender name/email.
            
            JSON:
            """
             label = 0
             meta_type = "synthetic-legitimate"
             principle = "N/A"

        # Generate
        response_content = generate_email(client, args.model, prompt)
        
        if response_content:
            try:
                # Clean up markdown
                cleaned_content = response_content.strip()
                if cleaned_content.startswith("```"):
                    first_newline = cleaned_content.find("\n")
                    if first_newline != -1:
                        cleaned_content = cleaned_content[first_newline+1:]
                    if cleaned_content.endswith("```"):
                        cleaned_content = cleaned_content[:-3]
                        
                data = json.loads(cleaned_content)
                record = {
                    "subject": data.get("subject", ""),
                    "body": data.get("body", ""),
                    "sender": data.get("sender", ""),
                    "label": label,
                    "principle": principle,
                    "language": "tr",
                    "type": meta_type
                }
                
                # Append immediately
                append_to_csv(record, output_path)
                pbar.update(1)

            except json.JSONDecodeError as e:
                print(f"\n[!] Failed to decode JSON: {e}")
                # Don't update pbar so we retry logic? 
                # Actually our tasks_to_run list is static. If we fail, we skip. 
                # To be truly robust we'd retry endlessly but that can freeze. 
                # Let's mostly rely on resume.
        else:
             print("\n[!] Failed to get response (likely rate limit).")
    
    pbar.close()
    print(f"\nBatch complete. Saved to: {output_path}")

if __name__ == "__main__":
    main()
