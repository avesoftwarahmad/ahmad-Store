# 🤖 **Ahmad Store LLM Service Setup Guide**

Complete guide to running your LLM service with RAG on Google Colab + ngrok.

---

## 📋 **What This Service Provides**

- ✅ **RAG (Retrieval Augmented Generation):** Answers questions using your knowledge base
- ✅ **FLAN-T5 Large:** Open-source LLM (780M parameters)
- ✅ **Vector Search:** FAISS for fast document retrieval
- ✅ **Flask API:** RESTful endpoints
- ✅ **Ngrok Tunnel:** Public URL for your service
- ✅ **15 Policy Documents:** Pre-loaded Ahmad Store policies

---

## 🚀 **Quick Start (Google Colab)**

### **Step 1: Open Google Colab**

1. Go to: https://colab.research.google.com
2. **File** → **New Notebook**
3. Name it: `Ahmad_Store_LLM_Service`

### **Step 2: Install Dependencies**

**Paste in Cell 1:**

```python
!pip install -q transformers torch sentence-transformers faiss-cpu flask pyngrok flask-cors
```

**Run the cell** (Shift + Enter)  
⏱️ Takes ~2-3 minutes

### **Step 3: Paste the Complete Code**

**In Cell 2, paste the entire `llm_service_colab.py` code**

You can find it in your project: `llm_service_colab.py`

### **Step 4: Get Your Ngrok Token**

1. Go to: https://ngrok.com
2. **Sign up** (free)
3. **Dashboard** → **Your Authtoken**
4. **Copy** the token (looks like: `2abc...xyz`)

### **Step 5: Run the Service**

**In Cell 2, at the bottom, run:**

```python
# The script will prompt you for your ngrok token
# Paste it when asked
```

**Expected output:**

```
📥 Loading FLAN-T5 Large model (this may take 2-3 minutes)...
✅ FLAN-T5 Large loaded successfully
🔍 Creating vector embeddings for knowledge base...
✅ FAISS index created with 15 documents
✅ Flask API configured with 5 endpoints

============================================================
✅ PUBLIC URL: https://abc-123-xyz.ngrok-free.app
============================================================

📋 Available endpoints:
  - https://abc-123-xyz.ngrok-free.app/health
  - https://abc-123-xyz.ngrok-free.app/chat (POST)
  - https://abc-123-xyz.ngrok-free.app/generate (POST)
  - https://abc-123-xyz.ngrok-free.app/ping

============================================================
✅ Flask server is running correctly
📊 Health check response: {'status': 'ok', 'model': 'google/flan-t5-large', 'docs_loaded': 15}

============================================================
🎉 SERVICE READY!
============================================================

📍 Your LLM endpoint: https://abc-123-xyz.ngrok-free.app

💡 Usage in your backend:
   LLM_ENDPOINT=https://abc-123-xyz.ngrok-free.app

⚠️  Keep this Colab running to maintain the ngrok tunnel
============================================================
```

### **Step 6: Copy Your Public URL**

Copy the URL that looks like:
```
https://abc-123-xyz.ngrok-free.app
```

---

## 🔧 **Connect to Your Backend**

### **For Render Deployment:**

1. Go to your Render service: `ahmad-store-api`
2. **Environment** tab
3. Find `LLM_ENDPOINT`
4. Paste your ngrok URL:
   ```
   LLM_ENDPOINT=https://abc-123-xyz.ngrok-free.app
   ```
5. **Save Changes**

### **For Local Development:**

In `apps/api/.env`:
```bash
LLM_ENDPOINT=https://abc-123-xyz.ngrok-free.app
```

Then restart your backend:
```bash
cd apps/api
npm start
```

---

## 🧪 **Testing Your LLM Service**

### **Test 1: Health Check**

```bash
curl https://abc-123-xyz.ngrok-free.app/health
```

**Expected:**
```json
{
  "status": "ok",
  "model": "google/flan-t5-large",
  "docs_loaded": 15,
  "embedder": "all-MiniLM-L6-v2",
  "prompts_available": ["base_retrieval_prompt", "complex_multi_doc_prompt", "refusal_and_clarification_prompt", "short_customer_facing_snippet"]
}
```

### **Test 2: Simple Chat**

```bash
curl -X POST https://abc-123-xyz.ngrok-free.app/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is your return policy?"}'
```

**Expected:**
```json
{
  "answer": "Ahmad Store offers a 30-day return policy...",
  "sources": [
    {"id": "POL-001", "title": "Return Policy"}
  ],
  "confidence": "high",
  "distances": [0.234, 0.456, 0.789]
}
```

### **Test 3: Simple Generation (Week 3 Compatible)**

```bash
curl -X POST https://abc-123-xyz.ngrok-free.app/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "You are Alex, a customer support agent. Answer: What are your shipping options?"}'
```

**Expected:**
```json
{
  "text": "We offer standard shipping (5-7 days), express (2-3 days), and next-day delivery..."
}
```

---

## 📊 **API Endpoints**

### **1. `/chat` (POST)** - RAG-based Q&A

**Request:**
```json
{
  "query": "How do I track my order?",
  "prompt_type": "base_retrieval_prompt"  // Optional
}
```

**Response:**
```json
{
  "answer": "You can track your order using...",
  "sources": [
    {"id": "POL-004", "title": "Order Tracking"}
  ],
  "confidence": "high",
  "distances": [0.123, 0.456, 0.789]
}
```

**Prompt Types:**
- `base_retrieval_prompt` (default) - Standard answers
- `complex_multi_doc_prompt` - Multi-document synthesis
- `refusal_and_clarification_prompt` - Handle unclear queries
- `short_customer_facing_snippet` - Ultra-concise (2 sentences max)

### **2. `/generate` (POST)** - Simple Text Generation

**Request:**
```json
{
  "prompt": "You are a helpful assistant. Answer: Hello!"
}
```

**Response:**
```json
{
  "text": "Hello! How can I help you today?"
}
```

### **3. `/health` (GET)** - Service Health

**Response:**
```json
{
  "status": "ok",
  "model": "google/flan-t5-large",
  "docs_loaded": 15,
  "embedder": "all-MiniLM-L6-v2",
  "prompts_available": ["base_retrieval_prompt", ...]
}
```

### **4. `/ping` (GET)** - Quick Check

**Response:**
```json
{
  "status": "LLM alive!",
  "model": "FLAN-T5 Large"
}
```

### **5. `/` (GET)** - Service Info

**Response:**
```json
{
  "service": "Ahmad Store LLM Service",
  "version": "1.0.0",
  "endpoints": {
    "chat": "POST /chat - RAG-based chat",
    "generate": "POST /generate - Simple text generation",
    "health": "GET /health - Service health",
    "ping": "GET /ping - Quick check"
  }
}
```

---

## 🔄 **How RAG Works**

1. **User Query:** "What is your return policy?"
2. **Embedding:** Convert query to vector
3. **Search:** Find top 3 most similar documents in FAISS
4. **Retrieve:** Get relevant policy documents
5. **Generate:** LLM creates answer using retrieved context
6. **Respond:** Return answer with sources and confidence

**Example Flow:**
```
Query: "Can I return my item?"
  ↓
FAISS Search → Finds: POL-001 (Return Policy), POL-008 (Cancellation)
  ↓
Context: "Ahmad Store offers 30-day returns... Orders can be cancelled..."
  ↓
FLAN-T5: Generates natural response
  ↓
Response: "Yes! We have a 30-day return policy. Items must be in original condition..."
```

---

## ⚠️ **Important Notes**

### **Keep Colab Running**

- ❌ If Colab disconnects, ngrok URL changes
- ✅ Keep the browser tab open
- ✅ Colab free tier: 12-hour sessions
- ✅ Pro tier: 24-hour sessions

### **Ngrok URL Changes**

Every time you restart:
- 🔄 New ngrok URL generated
- 🔄 Update `LLM_ENDPOINT` on Render
- 🔄 Update local `.env`

### **Free Tier Limits**

- **Colab:** 12 hours/session, GPU limited
- **Ngrok:** Unlimited requests, URL changes on restart
- **FLAN-T5:** Runs on Colab GPU/CPU

---

## 🆙 **Upgrading (Optional)**

### **Use Better Models**

Replace in Cell 4:
```python
# Option 1: Smaller, faster
model_name = "google/flan-t5-base"  # 250M params

# Option 2: Larger, better quality
model_name = "google/flan-t5-xl"    # 3B params (needs Colab Pro)

# Option 3: Different model
model_name = "EleutherAI/gpt-neo-1.3B"
```

### **Add More Policies**

Edit `KNOWLEDGE_BASE` in Cell 2:
```python
{
    "id": "POL-016",
    "title": "Your New Policy",
    "content": """Your policy content here..."""
}
```

### **Permanent Deployment**

**Instead of Colab + ngrok, deploy to:**

1. **Hugging Face Spaces:** Free, permanent hosting
2. **Render.com:** Deploy as separate service
3. **Railway.app:** Similar to Render
4. **Fly.io:** Global edge deployment

---

## 🐛 **Troubleshooting**

### **Issue: Model Loading Fails**

```
OutOfMemoryError
```

**Solution:**
- Use smaller model: `flan-t5-base`
- Enable GPU: **Runtime** → **Change runtime type** → **GPU**

### **Issue: Ngrok Connection Fails**

```
ngrok.NgrokException
```

**Solution:**
- Check ngrok token is correct
- Visit https://ngrok.com and verify account

### **Issue: Slow Responses**

```
Response takes 10+ seconds
```

**Solution:**
- ✅ Normal for FLAN-T5 Large on CPU
- ✅ Enable GPU in Colab
- ✅ Use `flan-t5-base` for faster responses
- ✅ Reduce `max_new_tokens` to 200

### **Issue: CORS Errors from Frontend**

```
Access-Control-Allow-Origin
```

**Solution:** Add to Flask app (Cell 7):
```python
from flask_cors import CORS
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
```

---

## 📊 **Performance**

| Model | Size | Speed (CPU) | Speed (GPU) | Quality |
|-------|------|-------------|-------------|---------|
| flan-t5-base | 250M | ~2s | ~0.5s | Good |
| flan-t5-large | 780M | ~5s | ~1s | Better |
| flan-t5-xl | 3B | ~15s | ~2s | Best |

**Recommendation:** `flan-t5-large` with Colab GPU ✅

---

## ✅ **Checklist**

### **Setup:**
- [ ] Open Google Colab
- [ ] Install dependencies
- [ ] Paste complete code
- [ ] Get ngrok token from ngrok.com
- [ ] Run the service
- [ ] Copy public URL

### **Integration:**
- [ ] Update `LLM_ENDPOINT` on Render
- [ ] OR update local `.env`
- [ ] Restart backend
- [ ] Test `/health` endpoint
- [ ] Test chat from frontend

### **Monitoring:**
- [ ] Keep Colab tab open
- [ ] Check ngrok dashboard for requests
- [ ] Monitor Colab session time
- [ ] Restart if session expires

---

## 🎯 **Summary**

**What You Get:**
- 🤖 FLAN-T5 Large LLM (780M parameters)
- 📚 15 pre-loaded store policies
- 🔍 FAISS vector search
- 🌐 Public ngrok URL
- ⚡ 5 REST API endpoints
- 🎯 RAG for accurate, grounded answers

**Total Setup Time:** ~10 minutes  
**Cost:** $0 (all free tier)  
**Uptime:** 12 hours/session (Colab free)

---

## 📞 **Support**

**If you need help:**
1. Check Colab logs for errors
2. Test `/health` endpoint first
3. Verify ngrok token is correct
4. Ensure GPU is enabled in Colab

**Resources:**
- Colab Docs: https://colab.research.google.com/
- Ngrok Docs: https://ngrok.com/docs
- FLAN-T5: https://huggingface.co/google/flan-t5-large

---

**🎉 Your LLM Service is Ready!**

Keep the Colab running and enjoy AI-powered support! 🚀

