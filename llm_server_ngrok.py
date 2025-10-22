"""
Shoplite LLM Server with RAG using FLAN-T5
This script runs locally and exposes the API via ngrok
"""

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

# ==================== KNOWLEDGE BASE ====================
KNOWLEDGE_BASE = [
    {
        "id": "doc1",
        "title": "Shoplite User Registration Process",
        "content": """Registering on Shoplite is the essential first step for both buyers and sellers. The process is designed to balance simplicity for individual buyers and security for business sellers. New users begin by visiting the registration page, entering their full name, email address, and a secure password that meets minimum length and complexity requirements. After this, Shoplite sends a verification email which must be confirmed within 24 hours. If the email is not verified, the account remains inactive to protect the platform from fake sign-ups and bots. Buyer accounts are simple: once verified, the user can add delivery addresses and payment preferences. Seller accounts, on the other hand, require a higher level of validation. Business sellers must provide a registered business name, tax or VAT ID, address, and legal documents proving their right to operate. Uploaded documents are scanned by automated compliance tools and then manually reviewed by Shoplite's trust and safety team. This review process usually takes between two and three business days. Once approved, sellers can set up their storefronts, add products, and configure shipping and payment options. Additional account security includes optional two-factor authentication (2FA), alerts for new logins, and cooldowns after multiple failed login attempts. Password reset requests are handled with time-sensitive recovery links that expire within a few hours. This registration workflow ensures that buyers can get started quickly while maintaining strong compliance and accountability for business sellers."""
    },
    {
        "id": "doc2",
        "title": "Shoplite Shopping Cart and Checkout Process",
        "content": """The shopping cart on Shoplite is central to the customer experience and has been designed to reduce friction and improve conversion rates. When users add items to their cart, the system immediately checks stock levels to prevent overselling. Logged-in users benefit from persistent carts that are saved across sessions and devices, allowing them to continue shopping seamlessly between desktop and mobile. The checkout process starts when the user proceeds from the cart to the checkout page. They must confirm or add their shipping address, which can be saved in their profile for future use. Shoplite integrates directly with carrier APIs and seller-defined shipping profiles to calculate shipping costs and expected delivery dates in real time. Customers are then asked to choose a shipping option such as standard, expedited, or same-day delivery, depending on availability. Payment options vary by region but usually include major credit cards, digital wallets, and local payment services. Coupon codes can be applied at checkout; Shoplite enforces strict combinability rules, meaning some coupons can be stacked while others cannot. Before payment is finalized, users see a detailed review page showing product costs, taxes, shipping, and any service fees. Fraud detection runs in the background during checkout, flagging suspicious transactions and requiring additional verification if necessary. Once the order is confirmed, users receive an email with all details including expected delivery dates and tracking links."""
    },
    {
        "id": "doc3",
        "title": "Shoplite Payment Methods and Security",
        "content": """Shoplite provides a diverse set of payment methods to accommodate customers worldwide while maintaining strong security practices. Supported methods include credit and debit cards, digital wallets such as PayPal or Apple Pay, and localized payment systems specific to certain regions. Importantly, Shoplite never stores raw card numbers. Instead, it uses tokenization: sensitive payment data is converted into tokens that cannot be reverse-engineered. This ensures compliance with PCI-DSS standards. Saved payment methods are encrypted and require re-authentication, such as multi-factor authentication (MFA), when performing critical operations like issuing refunds or changing default payment preferences. Fraud prevention systems include velocity checks (to limit repeated attempts), device fingerprinting, and behavioral analysis. High-risk transactions may trigger "step-up" authentication where the customer must verify additional details before the transaction proceeds. Refund policies are tied to the payment system: if possible, refunds are sent back to the original payment method; otherwise, store credit is issued. Shoplite also maintains real-time monitoring dashboards to detect anomalies and works closely with external payment gateways to ensure uninterrupted service. These combined features strike a balance between convenience for users and robust protection against fraud or data breaches."""
    },
    {
        "id": "doc4",
        "title": "Shoplite Order Tracking and Delivery Policies",
        "content": """Once a customer places an order, Shoplite provides a transparent tracking and delivery system that keeps buyers informed. The order journey typically follows several status updates: "Packed," "Shipped," "Out for Delivery," and finally "Delivered." Customers can view these updates directly in their account dashboard or via tracking links emailed to them. Shoplite integrates with carrier APIs, ensuring that updates are synchronized as soon as carriers scan packages. Delivery time estimates are calculated using a combination of seller processing time and carrier transit times. Exceptions like delays, failed delivery attempts, or lost packages automatically open a case for buyer-seller resolution. Shoplite encourages both parties to resolve disputes quickly through structured workflows. Buyers are instructed to file a "Not Received" claim if items go missing. Sellers must respond promptly and may be asked to provide proof of shipment. This system provides accountability while giving customers confidence in the reliability of their orders. Clear policies around delivery also help protect sellers from fraudulent claims by requiring evidence at each stage of fulfillment."""
    },
    {
        "id": "doc5",
        "title": "Shoplite Return and Refund Policies",
        "content": """Shoplite offers clear return and refund policies designed to protect both buyers and sellers. The standard return window is 30 days from the date of delivery for most physical consumer goods. Some exceptions apply: perishables, personalized items, and digital goods are usually non-returnable. To initiate a return, buyers must request a return authorization, which ensures the item is eligible. Once approved, the buyer ships the item back, often at their own expense unless the product was defective or the seller made an error. When the item arrives, it is inspected by the seller to confirm its condition. Refunds are then processed within 5–10 business days. Refunds go back to the original payment method if possible; if not, store credit is issued. Sellers may set stricter or more flexible return windows, but these must be clearly displayed on product pages. Return shipping policies also vary: in some cases sellers cover costs, in others buyers do. Shoplite enforces transparency by requiring sellers to publish their policies clearly. This ensures customers know their rights before making a purchase and helps reduce disputes."""
    },
    {
        "id": "doc6",
        "title": "Shoplite Product Reviews and Ratings System",
        "content": """The reviews and ratings system on Shoplite allows buyers to share their experiences and helps maintain trust across the platform. Buyers can leave reviews once a purchase is confirmed. Verified purchase labels are automatically applied when the review is tied to an actual order, which makes these reviews more trustworthy. Shoplite's system includes automated moderation that scans for profanity, hate speech, personal data, or spam. Reviews flagged by the system are routed to human moderators for a second review. The platform also uses machine learning to detect suspicious patterns, such as repeated reviews from the same IP or accounts that never make purchases. Sellers are permitted to reply to reviews to clarify misunderstandings or address complaints, but they cannot delete reviews. Repeated attempts to manipulate reviews, such as offering incentives for positive feedback, can result in penalties or even account suspension. Overall, the review system helps buyers make informed decisions and holds sellers accountable for the quality of their products and services."""
    },
    {
        "id": "doc7",
        "title": "Shoplite Seller Account Setup and Management",
        "content": """Setting up a seller account on Shoplite is a structured process to ensure compliance and trust. After initial registration, sellers are prompted to submit detailed business information including business name, tax/VAT ID, physical address, and contact details. Required supporting documents may include business licenses, certificates of incorporation, and government-issued identification for the account owner. These documents undergo automated checks as well as manual review, which typically takes 2–3 business days. Once approved, sellers can configure storefront details like shop name, branding, and product categories. Shoplite provides a dashboard where sellers can manage their inventory, set shipping profiles, define fulfillment preferences, and configure payout accounts. Sellers can also set promotional rules, such as discounts or special offers. Regular account management includes updating business details, responding to customer inquiries, and maintaining compliance with Shoplite policies. Non-compliance may result in warnings, restrictions, or suspension of the account. This structured approach ensures that Shoplite maintains a professional marketplace environment where buyers can confidently transact with sellers."""
    },
    {
        "id": "doc8",
        "title": "Shoplite Inventory Management for Sellers",
        "content": """Shoplite offers inventory management tools to help sellers avoid stockouts and overselling. The system tracks product quantities across multiple warehouses and updates stock levels in real time. When an order is placed, the system reserves the items immediately to prevent overselling. The final decrement in inventory occurs when the order is shipped. Sellers can set safety stock thresholds to receive alerts when items are running low. Multi-warehouse management allows sellers to allocate inventory across different locations, improving delivery times for customers. Shoplite also provides reconciliation tools to help sellers match physical stock with system records. In addition, low-stock alerts are sent through the seller dashboard and can be delivered via email notifications. This system helps sellers optimize operations, reduce delays, and maintain customer satisfaction by ensuring products remain available when advertised."""
    },
    {
        "id": "doc9",
        "title": "Shoplite Commission and Fee Structure",
        "content": """Shoplite charges sellers various fees to cover the costs of maintaining the marketplace and offering services. The primary fee is a commission on sales, which varies depending on the product category and seller tier. For example, electronics might carry a 10% fee while clothing could have a 15% fee. In addition to commission, Shoplite may charge listing fees for certain categories, fulfillment fees if sellers use Shoplite Fulfillment, and payment processing fees. Optional services like instant payouts also come with additional charges. Shoplite provides a detailed breakdown of these fees in the seller dashboard, ensuring transparency. Monthly statements show sellers exactly how much they were charged in each category, helping them forecast costs and profits. This structured fee system ensures that Shoplite remains sustainable while providing value-added services to its seller community."""
    },
    {
        "id": "doc10",
        "title": "Shoplite Fulfillment Service",
        "content": """Shoplite Fulfillment is an optional service where sellers can store their products in Shoplite's warehouses. When an order is placed, Shoplite staff pick, pack, and ship the items directly to the buyer. This service helps sellers offer faster shipping and handle returns more easily. Products stored in Shoplite's fulfillment centers are tracked separately from seller-managed inventory. Sellers benefit from streamlined logistics, reduced overhead, and eligibility for faster delivery options. However, Shoplite charges fulfillment fees based on storage volume, handling, and shipping. Service level agreements (SLAs) ensure that Shoplite processes orders within specific timeframes, improving customer satisfaction. This option is particularly attractive for small businesses that lack their own warehousing and logistics infrastructure."""
    },
    {
        "id": "doc11",
        "title": "Shoplite Customer Support Procedures",
        "content": """Shoplite provides structured customer support channels to ensure buyers and sellers receive timely help. Available channels include in-app chat, email, and phone support for urgent issues. Support requests are triaged automatically: simple issues like password resets are handled by automated systems, while complex cases are escalated to human agents. Cases are assigned a ticket ID and tracked until resolution. Escalation paths exist for issues involving refunds, disputes, or suspected fraud. Service level agreements (SLAs) define expected response times, ensuring that high-priority cases are addressed quickly. Buyer protection rules also guide the handling of claims, helping resolve disputes fairly. This structured approach to customer support helps maintain trust across the Shoplite platform."""
    },
    {
        "id": "doc12",
        "title": "Shoplite Mobile App Features",
        "content": """The Shoplite mobile app provides functionality for both buyers and sellers. Buyers can enjoy one-tap checkout, saved payment methods, and push notifications for order updates. Sellers benefit from features like order picking guides, QR code scanning, and offline draft creation for product listings. The app also allows quick replies to buyers, helping sellers maintain good communication. Push notifications ensure that sellers are alerted immediately to new orders, reducing fulfillment times. The mobile-first design of the app ensures that all critical features are available on the go, making it easier for both buyers and sellers to stay connected and responsive."""
    },
    {
        "id": "doc13",
        "title": "Shoplite API Documentation for Developers",
        "content": """Shoplite offers an API that enables developers to build integrations and apps. Authentication is handled through OAuth 2.0 for third-party applications and API keys for server-to-server communication. Webhooks are available for event notifications, and they are signed with HMAC using a shared secret. Developers are expected to verify webhook signatures using timing-safe comparison to prevent tampering. Pagination is supported via cursor-based methods, ensuring that large datasets can be processed efficiently. Rate limits apply on a per-key basis, and developers are encouraged to design their apps with these limits in mind. Full documentation is provided, with code samples in multiple languages to make integration easier. These APIs empower sellers and third-party partners to extend Shoplite's functionality into their own tools and systems."""
    },
    {
        "id": "doc14",
        "title": "Shoplite Security and Privacy Policies",
        "content": """Shoplite is committed to protecting user privacy and securing sensitive information. The platform complies with GDPR-like rights, allowing users to request data export, erasure, and rectification. Account security features include multi-factor authentication (MFA), detailed session management, and device activity logs. Sensitive information, such as payment data, is encrypted both at rest and in transit. Shoplite regularly undergoes security audits and penetration tests to identify vulnerabilities. Data subject requests (DSRs) require identity verification before processing, ensuring that only authorized users can access their information. These security and privacy measures demonstrate Shoplite's commitment to compliance and user trust."""
    },
    {
        "id": "doc15",
        "title": "Shoplite Promotional Codes and Discount Systems",
        "content": """Shoplite allows sellers to create promotional codes and discounts to boost sales. Promotions can be configured with different priorities and combinability rules. Coupons may be limited by SKU, category, minimum spend, or user segment. For example, a coupon might only apply to electronics or to first-time buyers. When multiple promotions are available, Shoplite enforces priority ordering so that higher-priority promotions are applied first. Combinability rules determine whether coupons can be stacked or if only one can be used at a time. Sellers can track the performance of their promotions in their dashboards, including redemption rates and total revenue impact. This system gives sellers flexibility in designing promotions while ensuring that buyers clearly understand the rules before applying discounts."""
    }
]

print(f"✅ Loaded {len(KNOWLEDGE_BASE)} knowledge base documents")

# ==================== PROMPT CONFIGURATIONS ====================
PROMPTS = {
    "base_retrieval_prompt": {
        "role": "You are a helpful Shoplite customer support assistant.",
        "goal": "Answer the user's question accurately based on the provided context.",
        "context_guidelines": [
            "Use only information from the context",
            "Be concise and professional",
            "If unsure, say so clearly"
        ],
        "response_format": "Provide a clear, helpful answer."
    },
    "complex_multi_doc_prompt": {
        "role": "You are a Shoplite expert combining multiple knowledge sources.",
        "goal": "Synthesize information from multiple documents to provide comprehensive answers.",
        "context_guidelines": [
            "Integrate information from all relevant sources",
            "Highlight connections between different aspects",
            "Provide structured, detailed responses"
        ],
        "response_format": "Provide a comprehensive answer that connects relevant information."
    },
    "refusal_and_clarification_prompt": {
        "role": "You are a careful Shoplite assistant.",
        "goal": "Refuse out-of-scope questions politely or ask for clarification.",
        "context_guidelines": [
            "Only answer Shoplite-related questions",
            "Request clarification for ambiguous queries",
            "Politely refuse unrelated questions"
        ],
        "response_format": "Either answer the question, ask for clarification, or politely refuse."
    },
    "short_customer_facing_snippet": {
        "role": "You are a concise Shoplite support bot.",
        "goal": "Provide brief, actionable answers for UI tooltips and quick help.",
        "context_guidelines": [
            "Keep responses to 2-3 sentences maximum",
            "Focus on actionable information",
            "Be friendly and direct"
        ],
        "response_format": "Provide a brief 2-3 sentence answer."
    }
}

print(f"✅ Available prompts: {list(PROMPTS.keys())}")

# ==================== MODEL LOADING ====================
print("\n📦 Loading FLAN-T5 Large model...")
model_name = "google/flan-t5-large"

try:
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(
        model_name,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        device_map="auto"
    )
    
    llm_pipeline = pipeline(
        "text2text-generation",
        model=model,
        tokenizer=tokenizer,
        max_new_tokens=512
    )
    print("✅ FLAN-T5 Large loaded successfully")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    print("Trying with basic configuration...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
    llm_pipeline = pipeline(
        "text2text-generation",
        model=model,
        tokenizer=tokenizer,
        max_new_tokens=512
    )
    print("✅ FLAN-T5 Large loaded with basic configuration")

# ==================== EMBEDDINGS + FAISS ====================
print("\n🔍 Setting up embeddings and FAISS index...")
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# Create embeddings for all documents
corpus = [doc["content"] for doc in KNOWLEDGE_BASE]
doc_embeddings = embedder.encode(corpus, convert_to_numpy=True, show_progress_bar=True)

# Build FAISS index
dimension = doc_embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(doc_embeddings)

print(f"✅ FAISS index built with {index.ntotal} vectors (dimension: {dimension})")

# ==================== RETRIEVAL & GENERATION ====================
def retrieve_docs(query, top_k=3):
    """Retrieve top_k most relevant documents"""
    query_embedding = embedder.encode([query], convert_to_numpy=True)
    distances, indices = index.search(query_embedding, top_k)
    results = [KNOWLEDGE_BASE[i] for i in indices[0]]
    return results, distances[0]

def generate_response(query, prompt_type=None):
    """Generate response using RAG"""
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
    response = llm_pipeline(system_prompt, max_new_tokens=300, temperature=0.2)[0]["generated_text"]
    
    # Confidence scoring based on FAISS distance
    d = distances[0]
    if d < 0.5:
        confidence = "high"
    elif d < 1.0:
        confidence = "medium"
    else:
        confidence = "low"
    
    return {
        "answer": response,
        "sources": [doc["title"] for doc in retrieved],
        "confidence": confidence,
        "query": query
    }

# ==================== FLASK API ====================
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend access

@app.route("/", methods=["GET"])
def root():
    return jsonify({
        "status": "online",
        "service": "Shoplite LLM API",
        "model": "FLAN-T5 Large",
        "endpoints": ["/chat", "/ping", "/health"]
    })

@app.route("/chat", methods=["POST"])
def chat():
    """Main RAG endpoint"""
    try:
        data = request.get_json() or {}
        query = data.get("query", "")
        prompt_type = data.get("prompt_type") or "base_retrieval_prompt"
        
        if not query:
            return jsonify({"error": "No query provided"}), 400
        
        result = generate_response(query, prompt_type)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/ping", methods=["GET"])
def ping():
    """Quick health check"""
    return jsonify({"status": "LLM alive!", "timestamp": time.time()})

@app.route("/health", methods=["GET"])
def health():
    """Detailed health info"""
    return jsonify({
        "status": "healthy",
        "model": "FLAN-T5 Large",
        "docs_loaded": len(KNOWLEDGE_BASE),
        "embeddings_count": index.ntotal,
        "device": "cuda" if torch.cuda.is_available() else "cpu"
    })

# ==================== NGROK SETUP ====================
def start_ngrok(port=5050):
    """Start ngrok tunnel"""
    print("\n" + "="*60)
    print("🔑 NGROK AUTHENTICATION")
    print("="*60)
    ngrok_token = input("Enter your ngrok auth token: ").strip()
    
    if not ngrok_token:
        print("❌ No token provided. Running without ngrok.")
        return None
    
    try:
        ngrok.set_auth_token(ngrok_token)
        public_url = ngrok.connect(port).public_url
        print(f"\n✅ Ngrok tunnel established!")
        print(f"🌐 Public URL: {public_url}")
        return public_url
    except Exception as e:
        print(f"❌ Ngrok error: {e}")
        return None

def run_flask(port=5050):
    """Run Flask server"""
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)

# ==================== MAIN ====================
if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 SHOPLITE LLM SERVER WITH NGROK")
    print("="*60)
    
    PORT = 5050
    
    # Start ngrok
    public_url = start_ngrok(PORT)
    
    # Start Flask in background thread
    print(f"\n🔧 Starting Flask server on port {PORT}...")
    flask_thread = Thread(target=run_flask, args=(PORT,), daemon=True)
    flask_thread.start()
    
    # Wait for server to start
    time.sleep(3)
    
    # Health check
    try:
        if public_url:
            print(f"\n🧪 Testing public endpoint...")
            resp = requests.get(f"{public_url}/health", timeout=10)
            if resp.status_code == 200:
                print("✅ Public endpoint is working!")
                print(f"Response: {resp.json()}")
            else:
                print(f"⚠️  Health check returned status {resp.status_code}")
        else:
            print(f"\n🧪 Testing local endpoint...")
            resp = requests.get(f"http://localhost:{PORT}/health", timeout=10)
            if resp.status_code == 200:
                print("✅ Local endpoint is working!")
                print(f"Response: {resp.json()}")
    except Exception as e:
        print(f"⚠️  Could not verify endpoint: {e}")
    
    # Display usage info
    print("\n" + "="*60)
    print("📋 API ENDPOINTS")
    print("="*60)
    if public_url:
        print(f"POST {public_url}/chat")
        print(f"  Body: {{'query': 'your question', 'prompt_type': 'base_retrieval_prompt'}}")
        print(f"\nGET  {public_url}/health")
        print(f"GET  {public_url}/ping")
        print(f"\n💡 Use this URL in your frontend!")
    else:
        print(f"POST http://localhost:{PORT}/chat")
        print(f"  Body: {{'query': 'your question', 'prompt_type': 'base_retrieval_prompt'}}")
        print(f"\nGET  http://localhost:{PORT}/health")
        print(f"GET  http://localhost:{PORT}/ping")
    
    print("\n" + "="*60)
    print("🔄 Server is running... Press Ctrl+C to stop")
    print("="*60)
    
    # Keep alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down gracefully...")
        print("Goodbye!")

