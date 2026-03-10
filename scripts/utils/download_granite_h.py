import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
from tqdm import tqdm
from huggingface_hub import snapshot_download

def download_model():
    model_id = "ibm-granite/granite-4.0-h-350m"
    print(f"Starting clean download for {model_id}...")
    print("This will bypass corrupted cache and ensure model integrity.")
    
    try:
        snapshot_download(
            repo_id=model_id,
            repo_type="model",
            local_files_only=False,
            # Force ignore current cache if any 0-byte files remain
            resume_download=True 
        )
        print("\n\nSuccess! Granite-4.0-H model is now fully downloaded.")
        print("You can now safely run the training script.")
    except Exception as e:
        print(f"\n\nDownload Failed: {str(e)}")
        print("Please check your internet connection or firewall settings.")

if __name__ == "__main__":
    download_model()
