"""
Ahmad Store - LLM Service with RAG
Complete implementation for Google Colab with ngrok
"""

# ===============================
# Cell 1: Install Dependencies
# ===============================
print("📦 Installing dependencies...")
# Run in Colab:
# !pip install -q transformers torch sentence-transformers faiss-cpu flask pyngrok

import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from flask import Flask, request, jsonify
from pyngrok import ngrok
from threading import Thread
import time
import requests

print("✅ All imports successful")

# ===============================
# Cell 2: Knowledge Base
# ===============================
KNOWLEDGE_BASE = [
    {
        "id": "POL-001",
        "title": "Return Policy",
        "content": """Ahmad Store offers a 30-day return policy for most items. Products must be in original condition with tags attached. Refunds are processed within 5-10 business days to the original payment method. Custom or personalized items cannot be returned. Customers are responsible for return shipping costs unless the item is defective or we made an error."""
    },
    {
        "id": "POL-002",
        "title": "Shipping Policy",
        "content": """We offer standard shipping (5-7 business days), express shipping (2-3 business days), and next-day delivery in select areas. All orders are processed within 24-48 hours. Free shipping is available on orders over $50. International shipping is available to select countries with customs duties paid by the customer."""
    },
    {
        "id": "POL-003",
        "title": "Payment Methods",
        "content": """Ahmad Store accepts major credit cards (Visa, Mastercard, American Express), PayPal, Apple Pay, and Google Pay. All transactions are encrypted and secure. We never store your card information. Payment is processed at the time of order placement."""
    },
    {
        "id": "POL-004",
        "title": "Order Tracking",
        "content": """Once your order ships, you'll receive a tracking number via email. You can track your order in real-time from your account dashboard or using the tracking link. Order statuses include: Pending, Processing, Shipped, Out for Delivery, and Delivered. If tracking shows no updates for 5 days, please contact support."""
    },
    {
        "id": "POL-005",
        "title": "Warranty Information",
        "content": """All electronics come with a 1-year manufacturer warranty. Clothing and accessories have a 90-day quality guarantee. Defective items can be replaced free of charge within the warranty period. Warranty claims require proof of purchase and must be initiated through our support team."""
    },
    {
        "id": "POL-006",
        "title": "Account Security",
        "content": """We use industry-standard encryption to protect your data. We recommend using strong passwords and enabling two-factor authentication. Never share your password with anyone. We will never ask for your password via email or phone. Report suspicious activity immediately to security@ahmadstore.com."""
    },
    {
        "id": "POL-007",
        "title": "Privacy Policy",
        "content": """We collect only necessary information to process your orders and improve your experience. Your data is never sold to third parties. You can request to view, update, or delete your data at any time. We use cookies to enhance your browsing experience. Read our full privacy policy for details."""
    },
    {
        "id": "POL-008",
        "title": "Cancellation Policy",
        "content": """Orders can be cancelled within 2 hours of placement for a full refund. After processing begins, cancellation may not be possible. If the order has shipped, you'll need to refuse delivery or return the item. Refunds for cancelled orders are processed within 3-5 business days."""
    },
    {
        "id": "POL-009",
        "title": "Product Quality Guarantee",
        "content": """All products sold on Ahmad Store meet our quality standards. We inspect items before shipping. If you receive a damaged or defective product, contact us within 7 days for a replacement or refund. Take photos of any damage as proof. Quality issues are resolved quickly and fairly."""
    },
    {
        "id": "POL-010",
        "title": "Customer Support",
        "content": """Our support team is available Monday-Friday 9AM-6PM EST via email at support@ahmadstore.com, live chat, or phone at 1-800-AHMAD-STORE. Response time is typically under 4 hours during business hours. For urgent issues, use live chat. We're committed to resolving all concerns quickly and professionally."""
    },
    {
        "id": "POL-011",
        "title": "Gift Cards",
        "content": """Gift cards are available in denominations from $10 to $500. They never expire and have no fees. Gift cards can be used for any product on our site. They cannot be redeemed for cash. Lost or stolen gift cards cannot be replaced, so treat them like cash."""
    },
    {
        "id": "POL-012",
        "title": "Promotions and Discounts",
        "content": """We regularly offer promotions via email and on our website. Discount codes cannot be combined unless stated. Promotions have expiration dates and terms clearly listed. Sale prices are final and cannot be combined with returns for price differences. Sign up for our newsletter to get exclusive deals."""
    },
    {
        "id": "POL-013",
        "title": "International Orders",
        "content": """We ship to over 50 countries worldwide. International shipping costs vary by destination and weight. Customs duties and taxes are the buyer's responsibility. Delivery times range from 7-21 business days depending on location. Some products may not be available for international shipping due to regulations."""
    },
    {
        "id": "POL-014",
        "title": "Bulk Orders",
        "content": """For orders over 50 units, contact our business sales team at business@ahmadstore.com for volume discounts. We offer special pricing for businesses, schools, and organizations. Custom invoicing and NET-30 payment terms available for qualified buyers. Bulk orders ship directly from our warehouse."""
    },
    {
        "id": "POL-015",
        "title": "Product Availability",
        "content": """Product availability is updated in real-time. If an item shows as in-stock, we have it ready to ship. Out-of-stock items can be backordered or you can join the waitlist. We'll notify you when items are back in stock. Popular items may sell out quickly during sales."""
    }
]

print(f"✅ Loaded {len(KNOWLEDGE_BASE)} knowledge base documents")

# ===============================
# Cell 3: Prompt Configurations
# ===============================
PROMPTS = {
    "base_retrieval_prompt": {
        "role": "You are Alex, a helpful customer support specialist at Ahmad Store.",
        "goal": "Answer customer questions accurately using the provided policy documents.",
        "context_guidelines": [
            "Use only information from the provided context",
            "Be friendly and professional",
            "Keep answers concise (2-3 sentences)",
            "If information is not in context, politely say you'll need to check with the team",
            "Never make up information"
        ],
        "response_format": "Provide a helpful answer based on the context above."
    },
    "complex_multi_doc_prompt": {
        "role": "You are Alex, a senior customer support specialist at Ahmad Store.",
        "goal": "Answer complex questions that may require information from multiple policies.",
        "context_guidelines": [
            "Synthesize information from multiple documents if needed",
            "Prioritize the most relevant information",
            "Be comprehensive but concise",
            "Reference specific policies when helpful"
        ],
        "response_format": "Provide a comprehensive answer combining relevant information from the context."
    },
    "refusal_and_clarification_prompt": {
        "role": "You are Alex, a customer support specialist at Ahmad Store.",
        "goal": "Handle questions outside your scope or requiring clarification.",
        "context_guidelines": [
            "Politely decline to answer questions outside Ahmad Store policies",
            "Ask for clarification if the question is unclear",
            "Redirect to appropriate channels if needed",
            "Stay professional and helpful"
        ],
        "response_format": "Politely explain limitations or ask for clarification."
    },
    "short_customer_facing_snippet": {
        "role": "You are Alex from Ahmad Store support.",
        "goal": "Provide ultra-concise answers suitable for UI tooltips or quick responses.",
        "context_guidelines": [
            "Maximum 2 sentences",
            "Focus on the most critical information",
            "Use simple language"
        ],
        "response_format": "Provide a brief, direct answer (max 2 sentences)."
    }
}

print("✅ Available prompts:", list(PROMPTS.keys()))

# ===============================
# Cell 4: Load Open Source LLM
# ===============================
print("📥 Loading FLAN-T5 Large model (this may take 2-3 minutes)...")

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

print("✅ FLAN-T5 Large loaded successfully")

# ===============================
# Cell 5: Embeddings + FAISS Index
# ===============================
print("🔍 Creating vector embeddings for knowledge base...")

embedder = SentenceTransformer("all-MiniLM-L6-v2")

corpus = [doc["content"] for doc in KNOWLEDGE_BASE]
doc_embeddings = embedder.encode(corpus, convert_to_numpy=True, show_progress_bar=True)

dimension = doc_embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)  # L2 distance search
index.add(doc_embeddings)

print(f"✅ FAISS index created with {len(KNOWLEDGE_BASE)} documents")

# Retrieve top_k most relevant docs given a query
def retrieve_docs(query, top_k=3):
    query_embedding = embedder.encode([query], convert_to_numpy=True)
    distances, indices = index.search(query_embedding, top_k)
    results = [KNOWLEDGE_BASE[i] for i in indices[0]]
    return results, distances[0]

# ===============================
# Cell 6: Response Generation
# ===============================
def generate_response(query, prompt_type=None):
    """Generate response using RAG approach"""
    if not prompt_type or prompt_type not in PROMPTS:
        prompt_type = "base_retrieval_prompt"
    
    # Retrieve context documents
    retrieved, distances = retrieve_docs(query)
    context_text = "\n\n".join([f"{doc['title']}: {doc['content']}" for doc in retrieved])
    
    # Build system prompt
    prompt_cfg = PROMPTS[prompt_type]
    system_prompt = f"""{prompt_cfg['role']}
Goal: {prompt_cfg['goal']}

Context Guidelines:
{'; '.join(prompt_cfg['context_guidelines'])}

User Query: {query}

Context:
{context_text}

{prompt_cfg['response_format']}
"""
    
    # Generate response
    response = llm_pipeline(system_prompt, max_new_tokens=300, temperature=0.7)[0]["generated_text"]
    
    # Confidence scoring (based on FAISS distance)
    d = distances[0]
    if d < 0.5:
        confidence = "high"
    elif d < 1.0:
        confidence = "medium"
    else:
        confidence = "low"
    
    return {
        "answer": response,
        "sources": [{"id": doc["id"], "title": doc["title"]} for doc in retrieved],
        "confidence": confidence,
        "distances": distances.tolist()
    }

print("✅ Response generation function ready")

# ===============================
# Cell 7: Flask API
# ===============================
app = Flask(__name__)

@app.route("/chat", methods=["POST"])
def chat():
    """Main RAG endpoint"""
    try:
        data = request.get_json() or {}
        query = data.get("query", "")
        prompt_type = data.get("prompt_type") or "base_retrieval_prompt"
        
        if not query:
            return jsonify({"error": "Query is required"}), 400
        
        result = generate_response(query, prompt_type)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/generate", methods=["POST"])
def generate():
    """Simple generation endpoint (compatible with Week 3 format)"""
    try:
        data = request.get_json() or {}
        prompt = data.get("prompt", "")
        
        if not prompt:
            return jsonify({"error": "Prompt is required"}), 400
        
        response = llm_pipeline(prompt, max_new_tokens=200, temperature=0.7)[0]["generated_text"]
        return jsonify({"text": response})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/ping", methods=["GET"])
def ping():
    """Quick health check"""
    return jsonify({"status": "LLM alive!", "model": "FLAN-T5 Large"})

@app.route("/health", methods=["GET"])
def health():
    """Detailed health info"""
    return jsonify({
        "status": "ok",
        "model": "google/flan-t5-large",
        "docs_loaded": len(KNOWLEDGE_BASE),
        "embedder": "all-MiniLM-L6-v2",
        "prompts_available": list(PROMPTS.keys())
    })

@app.route("/", methods=["GET"])
def home():
    """Home endpoint"""
    return jsonify({
        "service": "Ahmad Store LLM Service",
        "version": "1.0.0",
        "endpoints": {
            "chat": "POST /chat - RAG-based chat",
            "generate": "POST /generate - Simple text generation",
            "health": "GET /health - Service health",
            "ping": "GET /ping - Quick check"
        }
    })

print("✅ Flask API configured with 5 endpoints")

# ===============================
# Cell 8: Ngrok Tunnel Setup
# ===============================
def start_service(ngrok_token):
    """Start Flask server with ngrok tunnel"""
    
    # Set ngrok auth token
    ngrok.set_auth_token(ngrok_token)
    
    # Start ngrok tunnel
    public_url = ngrok.connect(5050)
    print(f"\n{'='*60}")
    print(f"✅ PUBLIC URL: {public_url}")
    print(f"{'='*60}\n")
    print("📋 Available endpoints:")
    print(f"  - {public_url}/health")
    print(f"  - {public_url}/chat (POST)")
    print(f"  - {public_url}/generate (POST)")
    print(f"  - {public_url}/ping")
    print(f"\n{'='*60}")
    
    # Run Flask in background thread
    def run_app():
        app.run(port=5050, use_reloader=False, threaded=True)
    
    thread = Thread(target=run_app, daemon=True)
    thread.start()
    
    # Wait for server to start
    time.sleep(3)
    
    # Health check
    try:
        resp = requests.get(f"{public_url}/health")
        if resp.status_code == 200:
            print("✅ Flask server is running correctly")
            print(f"📊 Health check response: {resp.json()}")
        else:
            print(f"⚠️  Server started but health check failed. Status: {resp.status_code}")
    except Exception as e:
        print(f"❌ Could not reach server: {e}")
    
    return public_url

# ===============================
# Main Execution
# ===============================
if __name__ == "__main__":
    print("\n🚀 Ahmad Store LLM Service with RAG\n")
    
    # Get ngrok token
    ngrok_token = input("Enter your ngrok auth token: ").strip()
    
    if not ngrok_token:
        print("❌ Ngrok token is required!")
    else:
        public_url = start_service(ngrok_token)
        
        print("\n" + "="*60)
        print("🎉 SERVICE READY!")
        print("="*60)
        print(f"\n📍 Your LLM endpoint: {public_url}")
        print("\n💡 Usage in your backend:")
        print(f'   LLM_ENDPOINT={public_url}')
        print("\n⚠️  Keep this Colab running to maintain the ngrok tunnel")
        print("="*60 + "\n")
        
        # Test the service
        print("🧪 Testing the service...")
        try:
            test_query = {"query": "What is your return policy?"}
            resp = requests.post(f"{public_url}/chat", json=test_query)
            if resp.status_code == 200:
                result = resp.json()
                print(f"\n✅ Test query successful!")
                print(f"Q: {test_query['query']}")
                print(f"A: {result['answer']}")
                print(f"Confidence: {result['confidence']}")
            else:
                print(f"❌ Test failed: {resp.status_code}")
        except Exception as e:
            print(f"❌ Test error: {e}")
        
        # Keep running
        print("\n⏳ Service is running. Press Ctrl+C to stop...\n")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Shutting down service...")

