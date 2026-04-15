import os
import json
import boto3
import torch
import torch.nn.functional as F
import torchvision.models as models
import torch.nn as nn
from transformers import DistilBertForSequenceClassification, DistilBertTokenizer
from PIL import Image
import torchvision.transforms as transforms
import base64
import io


os.environ["TRANSFORMERS_CACHE"] = "/tmp/hf_cache"
os.environ["HF_HOME"] = "/tmp/hf_cache"
# S3 config
S3_BUCKET = "multimodal-sentiment-saurav"
REGION = "ap-south-1"

device = torch.device("cpu")  # Lambda uses CPU

def load_models():
    s3 = boto3.client("s3", region_name=REGION)

    # Download CV model
    s3.download_file(S3_BUCKET, "models/cv_model.pth", "/tmp/cv_model.pth")
    cv_model = models.mobilenet_v2()
    cv_model.classifier[1] = nn.Linear(cv_model.last_channel, 7)
    cv_model.load_state_dict(torch.load("/tmp/cv_model.pth", map_location=device))
    cv_model.eval()

    # Download NLP model
    os.makedirs("/tmp/nlp_model", exist_ok=True)
    for f in ["config.json", "model.safetensors", "tokenizer_config.json",
              "vocab.txt", "tokenizer.json"]:
        try:
            s3.download_file(S3_BUCKET, f"models/nlp_model/{f}", f"/tmp/nlp_model/{f}")
        except:
            pass

    nlp_model = DistilBertForSequenceClassification.from_pretrained("/tmp/nlp_model")
    nlp_model.eval()
    tokenizer = DistilBertTokenizer.from_pretrained("/tmp/nlp_model")

    return cv_model, nlp_model, tokenizer

# Load once on cold start
cv_model, nlp_model, tokenizer = load_models()

def predict(text, image_base64):
    # NLP
    inputs = tokenizer(text, return_tensors="pt",
                      max_length=128, truncation=True,
                      padding="max_length")
    with torch.no_grad():
        nlp_out = nlp_model(**inputs)
        nlp_score = F.softmax(nlp_out.logits, dim=1)[0][1].item()

    # CV
    emotion_labels = ["angry","disgust","fear","happy","neutral","sad","surprise"]
    positive_emotions = ["happy", "surprise", "neutral"]

    img_bytes = base64.b64decode(image_base64)
    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    transform = transforms.Compose([
        transforms.Resize((48, 48)),
        transforms.ToTensor(),
        transforms.Normalize([0.5], [0.5])
    ])
    img_tensor = transform(img).unsqueeze(0)

    with torch.no_grad():
        cv_out = cv_model(img_tensor)
        cv_probs = F.softmax(cv_out, dim=1)
        emotion = emotion_labels[cv_probs.argmax().item()]
        cv_score = sum(cv_probs[0][emotion_labels.index(e)].item()
                      for e in positive_emotions)

    final_score = 0.6 * nlp_score + 0.4 * cv_score

    return {
        "sentiment": "Positive" if final_score > 0.5 else "Negative",
        "confidence": round(final_score * 100, 2),
        "nlp_score": round(nlp_score * 100, 2),
        "cv_score": round(cv_score * 100, 2),
        "detected_emotion": emotion
    }

def lambda_handler(event, context):
    try:
        body = json.loads(event["body"])
        text = body["text"]
        image_base64 = body["image"]
        result = predict(text, image_base64)
        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(result)
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }