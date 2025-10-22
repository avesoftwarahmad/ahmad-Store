# ============================================================================
# CELL 1: Install Dependencies (Run this FIRST!)
# Copy everything below this line into Colab Cell 1
# ============================================================================

!pip install -q transformers torch sentence-transformers faiss-cpu flask pyngrok flask-cors requests

print("\n✅ Dependencies installed! Now run Cell 2")

# ============================================================================
# END OF CELL 1
# ============================================================================




# ============================================================================
# CELL 2: Complete LLM Service Setup (Run AFTER Cell 1)
# Copy everything below this line into Colab Cell 2
# ============================================================================

import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS
from pyngrok import ngrok
from threading import Thread
import time
import requests

print("✅ Imports successful\n")

# Knowledge Base
KNOWLEDGE_BASE = [
    {
        "id": "POL-001",
        "title": "Return Policy",
        "content": "Ahmad Store offers a 30-day return policy for most items. Products must be in original condition with tags attached. Refunds are processed within 5-10 business days to the original payment method. Custom or personalized items cannot be returned. Customers are responsible for return shipping costs unless the item is defective or we made an error."
    },
    {
        "id": "POL-002",
        "title": "Shipping Policy",
        "content": "We offer standard shipping (5-7 business days), express shipping (2-3 business days), and next-day delivery in select areas. All orders are processed within 24-48 hours. Free shipping is available on orders over $50. International shipping is available to select countries with customs duties paid by the customer."
    },
    {
        "id": "POL-003",
        "title": "Payment Methods",
        "content": "Ahmad Store accepts major credit cards (Visa, Mastercard, American Express), PayPal, Apple Pay, and Google Pay. All transactions are encrypted and secure. We never store your card information. Payment is processed at the time of order placement."
    },
    {
        "id": "POL-004",
        "title": "Order Tracking",
        "content": "Once your order ships, you'll receive a tracking number via email. You can track your order in real-time from your account dashboard or using the tracking link. Order statuses include: Pending, Processing, Shipped, Out for Delivery, and Delivered. If tracking shows no updates for 5 days, please contact support."
    },
    {
        "id": "POL-005",
        "title": "Warranty Information",
        "content": "All electronics come with a 1-year manufacturer warranty. Clothing and accessories have a 90-day quality guarantee. Defective items can be replaced free of charge within the warranty period. Warranty claims require proof of purchase and must be initiated through our support team."
    },
    {
        "id": "POL-006",
        "title": "Customer Support",
        "content": "Our support team is available Monday-Friday 9AM-6PM EST via email at support@ahmadstore.com, live chat, or phone at 1-800-AHMAD-STORE. Response time is typically under 4 hours during business hours. For urgent issues, use live chat. We're committed to resolving all concerns quickly and professionally."
    },
    {
        "id": "POL-007",
        "title": "Privacy Policy",
        "content": "We collect only necessary information to process your orders and improve your experience. Your data is never sold to third parties. You can request to view, update, or delete your data at any time. We use cookies to enhance your browsing experience."
    },
    {
        "id": "POL-008",
        "title": "Cancellation Policy",
        "content": "Orders can be cancelled within 2 hours of placement for a full refund. After processing begins, cancellation may not be possible. If the order has shipped, you'll need to refuse delivery or return the item. Refunds for cancelled orders are processed within 3-5 business days."
    },
    {
        "id": "POL-009",
        "title": "Product Quality Guarantee",
        "content": "All products sold on Ahmad Store meet our quality standards. We inspect items before shipping. If you receive a damaged or defective product, contact us within 7 days for a replacement or refund. Take photos of any damage as proof."
    },
    {
        "id": "POL-010",
        "title": "Gift Cards and Promotions",
        "content": "Gift cards are available in denominations from $10 to $500. They never expire and have no fees. Discount codes cannot be combined unless stated. We regularly offer promotions via email. Sign up for our newsletter to get exclusive deals."
    }
]

print(f"✅ Loaded {len(KNOWLEDGE_BASE)} policy documents\n")

# Load FLAN-T5 Model
print("📥 Loading FLAN-T5 Large model (2-3 minutes)...")
model_name = "google/flan-t5-large"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(
    model_name,
    torch_dtype=torch.float16,
    device_map="auto"
)
llm_pipeline = pipeline(
    "text2text-generation",
    model=model,
    tokenizer=tokenizer,
    max_new_tokens=512
)
print("✅ FLAN-T5 Large loaded!\n")

# Create FAISS Index
print("🔍 Creating embeddings...")
embedder = SentenceTransformer("all-MiniLM-L6-v2")
corpus = [doc["content"] for doc in KNOWLEDGE_BASE]
doc_embeddings = embedder.encode(corpus, convert_to_numpy=True, show_progress_bar=True)
dimension = doc_embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(doc_embeddings)
print(f"✅ FAISS index ready!\n")

# RAG Functions
def retrieve_docs(query, top_k=2):
    query_embedding = embedder.encode([query], convert_to_numpy=True)
    distances, indices = index.search(query_embedding, top_k)
    results = [KNOWLEDGE_BASE[i] for i in indices[0]]
    return results, distances[0]

def generate_response(query):
    retrieved, distances = retrieve_docs(query)
    context = "\n\n".join([f"{doc['title']}: {doc['content']}" for doc in retrieved])
    
    prompt = f"""You are Alex, a friendly customer support specialist at Ahmad Store.

Answer the customer's question using ONLY the information below.
Be helpful, professional, and concise (2-3 sentences).

Customer Question: {query}

Available Information:
{context}

Answer:"""
    
    response = llm_pipeline(prompt, max_new_tokens=200, temperature=0.7)[0]["generated_text"]
    confidence = "high" if distances[0] < 0.5 else "medium" if distances[0] < 1.0 else "low"
    
    return {
        "answer": response,
        "sources": [{"id": doc["id"], "title": doc["title"]} for doc in retrieved],
        "confidence": confidence
    }

# Flask API
app = Flask(__name__)
CORS(app)

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "Ahmad Store LLM Service",
        "status": "running",
        "model": "FLAN-T5 Large"
    })

@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json() or {}
        query = data.get("query", "")
        if not query:
            return jsonify({"error": "Query required"}), 400
        result = generate_response(query)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.get_json() or {}
        prompt = data.get("prompt", "")
        if not prompt:
            return jsonify({"error": "Prompt required"}), 400
        response = llm_pipeline(prompt, max_new_tokens=200, temperature=0.7)[0]["generated_text"]
        return jsonify({"text": response})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "model": "google/flan-t5-large",
        "docs_loaded": len(KNOWLEDGE_BASE)
    })

@app.route("/ping", methods=["GET"])
def ping():
    return jsonify({"status": "alive"})

print("✅ Flask API ready!")
print("\n👉 Now run Cell 3 to start the service!\n")

# ============================================================================
# END OF CELL 2
# ============================================================================




# ============================================================================
# CELL 3: Start Service with Ngrok (Run AFTER Cell 2)
# Copy everything below this line into Colab Cell 3
# ============================================================================

# Get ngrok token
print("🔑 Get your ngrok token from: https://dashboard.ngrok.com/get-started/your-authtoken\n")
ngrok_token = input("Paste your ngrok token here: ").strip()

if not ngrok_token:
    print("❌ ERROR: Ngrok token required!")
    print("Get it free at: https://ngrok.com/signup")
else:
    # Set token and start tunnel
    ngrok.set_auth_token(ngrok_token)
    public_url = ngrok.connect(5050)
    
    print("\n" + "="*70)
    print("🎉 SUCCESS! Your LLM Service is LIVE!")
    print("="*70)
    print(f"\n📍 PUBLIC URL: {public_url}")
    print(f"\n📋 Endpoints:")
    print(f"   • {public_url}/health")
    print(f"   • {public_url}/chat (POST)")
    print(f"   • {public_url}/generate (POST)")
    print(f"\n💡 Add to Render environment:")
    print(f"   LLM_ENDPOINT={public_url}")
    print("\n⚠️  Keep this notebook running!")
    print("="*70 + "\n")
    
    # Start Flask
    def run_flask():
        app.run(port=5050, use_reloader=False, threaded=True)
    
    thread = Thread(target=run_flask, daemon=True)
    thread.start()
    time.sleep(2)
    
    # Test
    try:
        resp = requests.get(f"{public_url}/health", timeout=10)
        if resp.status_code == 200:
            print("✅ Service running!")
            print(f"📊 {resp.json()}\n")
    except:
        pass
    
    # Test chat
    print("🧪 Testing...")
    try:
        test = requests.post(
            f"{public_url}/chat",
            json={"query": "What is your return policy?"},
            timeout=30
        )
        if test.status_code == 200:
            result = test.json()
            print("✅ Test successful!")
            print(f"Q: What is your return policy?")
            print(f"A: {result['answer']}\n")
    except:
        pass
    
    print("="*70)
    print(f"✅ COPY THIS URL: {public_url}")
    print("="*70)
    
    # Keep running
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n👋 Service stopped")

# ============================================================================
# END OF CELL 3
# ============================================================================

