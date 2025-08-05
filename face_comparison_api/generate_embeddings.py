import os
import sys
import json
from deepface import DeepFace
import logging

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_config():
    config_name = os.environ.get('FLASK_ENV', 'production')
    return config[config_name]

def generate_embeddings():
    cfg = get_config()
    IMAGE_REPO_DIR = cfg.IMAGE_REPOSITORY_DIR
    EMBEDDINGS_FILE = cfg.EMBEDDINGS_FILE
    
    # Ensure directories exist
    os.makedirs(os.path.dirname(EMBEDDINGS_FILE), exist_ok=True)
    os.makedirs(IMAGE_REPO_DIR, exist_ok=True)
    
    embeddings_data = []
    
    if not os.path.exists(IMAGE_REPO_DIR):
        logger.error(f"Image repository directory not found: {IMAGE_REPO_DIR}")
        return
    
    for filename in os.listdir(IMAGE_REPO_DIR):
        if filename.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".bmp")):
            image_path = os.path.join(IMAGE_REPO_DIR, filename)
            try:
                # Represent the face as a vector
                embedding = DeepFace.represent(img_path=image_path, model_name="Facenet", enforce_detection=False)[0]["embedding"]
                embeddings_data.append({
                    "filename": filename,
                    "path": image_path,
                    "embedding": embedding
                })
                logger.info(f"Generated embedding for {filename}")
            except Exception as e:
                logger.error(f"Could not generate embedding for {filename}: {e}")
    
    with open(EMBEDDINGS_FILE, "w") as f:
        json.dump(embeddings_data, f, indent=4)
    logger.info(f"Saved {len(embeddings_data)} embeddings to {EMBEDDINGS_FILE}")

if __name__ == "__main__":
    generate_embeddings()


