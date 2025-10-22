# 🚀 **Google Colab - Quick Start Guide**

## ⚡ **Super Simple 3-Step Setup**

### **Step 1: Upload Notebook to Colab**

1. **Download:** `Ahmad_Store_LLM_Service.ipynb` from the repository
2. **Go to:** https://colab.research.google.com
3. **Click:** "Upload" → Select the `.ipynb` file
4. **OR:** File → Upload notebook

### **Step 2: Run Each Cell in Order**

#### **Cell 1: Install Dependencies** ⏱️ 2-3 minutes
```python
# Just click ▶️ Run
# Wait for "✅ All dependencies installed successfully!"
```

#### **Cell 2: Load Models** ⏱️ 2-3 minutes
```python
# Click ▶️ Run after Cell 1 completes
# Wait for "✅ Flask API configured"
```

#### **Cell 3: Start Service** ⏱️ 10 seconds
```python
# You'll be prompted for ngrok token
# Get it from: https://dashboard.ngrok.com/get-started/your-authtoken
# Paste it and press Enter
```

### **Step 3: Copy Your URL**

**You'll see:**
```
============================================================
🎉 SUCCESS! Your LLM Service is now LIVE!
============================================================

📍 PUBLIC URL: https://abc-123-xyz.ngrok-free.app

📋 Available endpoints:
   • Health: https://abc-123-xyz.ngrok-free.app/health
   • Chat:   https://abc-123-xyz.ngrok-free.app/chat (POST)
   • Generate: https://abc-123-xyz.ngrok-free.app/generate (POST)
   • Ping:   https://abc-123-xyz.ngrok-free.app/ping

💡 Usage in your backend:
   LLM_ENDPOINT=https://abc-123-xyz.ngrok-free.app

⚠️  Keep this Colab notebook running!
============================================================
```

**Copy the URL:** `https://abc-123-xyz.ngrok-free.app`

---

## 🔧 **Use the URL in Your Backend**

### **For Render:**
1. Go to your service: `ahmad-store-api`
2. **Environment** tab
3. Edit `LLM_ENDPOINT`
4. Paste: `https://abc-123-xyz.ngrok-free.app`
5. Save

### **For Local Development:**
In `apps/api/.env`:
```bash
LLM_ENDPOINT=https://abc-123-xyz.ngrok-free.app
```

---

## ✅ **Test It**

### **Quick Test:**
```bash
curl https://abc-123-xyz.ngrok-free.app/health
```

### **Chat Test:**
```bash
curl -X POST https://abc-123-xyz.ngrok-free.app/chat \
  -H "Content-Type: application/json" \
  -d '{"query":"What is your return policy?"}'
```

---

## ⚠️ **Important Notes**

1. **Keep Colab Running:** If you close the tab, the service stops
2. **12-Hour Limit:** Colab free tier disconnects after 12 hours
3. **URL Changes:** Every time you restart, you get a new ngrok URL
4. **GPU Recommended:** Runtime → Change runtime type → GPU (faster responses)

---

## 🐛 **Troubleshooting**

### **"ModuleNotFoundError: No module named 'faiss'"**
**Solution:** You skipped Cell 1! Run Cell 1 first, wait for it to complete, THEN run Cell 2.

### **"ngrok.NgrokException"**
**Solution:** 
- Check your ngrok token is correct
- Get a new one from https://dashboard.ngrok.com/get-started/your-authtoken

### **Slow Responses (10+ seconds)**
**Solution:**
- Enable GPU: Runtime → Change runtime type → GPU
- Or use smaller model: Change `flan-t5-large` to `flan-t5-base` in Cell 2

### **Colab Disconnects**
**Solution:**
- Colab free: 12-hour limit
- Keep browser tab active
- Consider Colab Pro for 24-hour sessions

---

## 📊 **Expected Timeline**

| Step | Time | Status |
|------|------|--------|
| Cell 1: Install deps | 2-3 min | Wait for ✅ |
| Cell 2: Load models | 2-3 min | Wait for ✅ |
| Cell 3: Start service | 10 sec | Copy URL |
| **Total** | **~6 minutes** | **Ready!** |

---

## 🎯 **Quick Checklist**

- [ ] Uploaded `.ipynb` to Colab
- [ ] Ran Cell 1 (install dependencies)
- [ ] Waited for Cell 1 to complete
- [ ] Ran Cell 2 (load models)
- [ ] Waited for Cell 2 to complete
- [ ] Got ngrok token from https://ngrok.com
- [ ] Ran Cell 3 (start service)
- [ ] Pasted ngrok token
- [ ] Copied public URL
- [ ] Updated `LLM_ENDPOINT` on Render or local `.env`
- [ ] Tested `/health` endpoint
- [ ] Kept Colab tab open

---

## 📞 **Still Having Issues?**

**Common Fix:** Just restart from the beginning:
1. Runtime → Restart runtime
2. Run Cell 1 → Wait
3. Run Cell 2 → Wait  
4. Run Cell 3 → Enter ngrok token

**Works 99% of the time!** ✅

---

**Total Setup Time:** 6 minutes  
**Cost:** $0 (completely free)  
**Uptime:** 12 hours per session

🎉 **Your LLM is now live and ready!**

