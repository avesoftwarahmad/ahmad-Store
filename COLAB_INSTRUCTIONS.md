# ⚡ **SUPER FAST COLAB SETUP**

## 🎯 **3 Simple Steps**

### **Step 1: Open Google Colab**
Go to: https://colab.research.google.com

### **Step 2: Create 3 Cells**

1. Click **"+ Code"** to add a cell
2. Do this 3 times (you'll have 3 empty cells)

### **Step 3: Copy & Paste**

Open the file: **`COLAB_PASTE_THIS.py`**

**Then:**

1. **Copy CELL 1 code** (from `# CELL 1` to `# END OF CELL 1`)
   - Paste into Colab Cell 1
   - Click ▶️ Run
   - **Wait 2-3 minutes** for "✅ Dependencies installed!"

2. **Copy CELL 2 code** (from `# CELL 2` to `# END OF CELL 2`)
   - Paste into Colab Cell 2
   - Click ▶️ Run
   - **Wait 2-3 minutes** for "✅ Flask API ready!"

3. **Copy CELL 3 code** (from `# CELL 3` to `# END OF CELL 3`)
   - Paste into Colab Cell 3
   - Click ▶️ Run
   - When prompted, paste your ngrok token
   - **Copy the URL** that appears!

---

## 🔑 **Getting Ngrok Token**

1. Go to: https://ngrok.com/signup
2. Sign up (free)
3. Dashboard: https://dashboard.ngrok.com/get-started/your-authtoken
4. **Copy the token** (looks like: `2abc...xyz`)

---

## ✅ **What You'll See**

After running Cell 3:

```
============================================================
🎉 SUCCESS! Your LLM Service is LIVE!
============================================================

📍 PUBLIC URL: https://abc-123-xyz.ngrok-free.app

📋 Endpoints:
   • https://abc-123-xyz.ngrok-free.app/health
   • https://abc-123-xyz.ngrok-free.app/chat (POST)
   • https://abc-123-xyz.ngrok-free.app/generate (POST)

💡 Add to Render environment:
   LLM_ENDPOINT=https://abc-123-xyz.ngrok-free.app

⚠️  Keep this notebook running!
============================================================

✅ Service running!
📊 {'status': 'ok', 'model': 'google/flan-t5-large', 'docs_loaded': 10}

🧪 Testing...
✅ Test successful!
Q: What is your return policy?
A: We have a 30-day return policy for most items...

============================================================
✅ COPY THIS URL: https://abc-123-xyz.ngrok-free.app
============================================================
```

**COPY THE URL!** 👆

---

## 🔧 **Use the URL**

### **On Render:**
1. Go to your service: `ahmad-store-api`
2. **Environment** tab
3. Edit `LLM_ENDPOINT`
4. Paste: `https://abc-123-xyz.ngrok-free.app`
5. Save

### **Locally:**
In `apps/api/.env`:
```bash
LLM_ENDPOINT=https://abc-123-xyz.ngrok-free.app
```

---

## ⚠️ **Important**

1. **Keep Colab running** - Don't close the tab!
2. **URL changes** - Every restart = new URL
3. **12-hour limit** - Colab free tier disconnects after 12 hours
4. **Enable GPU** - Runtime → Change runtime type → GPU (faster)

---

## 🐛 **Troubleshooting**

### **Error: "No module named 'faiss'"**
- You skipped Cell 1!
- Run Cell 1 first, wait for it to finish
- Then run Cell 2

### **Error: "ngrok.NgrokException"**
- Wrong token
- Get new one: https://dashboard.ngrok.com/get-started/your-authtoken

### **Slow responses**
- Enable GPU: Runtime → Change runtime type → GPU

### **Colab disconnected**
- Just restart from Cell 1
- Takes 6 minutes total

---

## 📊 **Timeline**

| Cell | What it does | Time |
|------|--------------|------|
| Cell 1 | Install deps | 2-3 min |
| Cell 2 | Load model | 2-3 min |
| Cell 3 | Start service | 10 sec |
| **Total** | **Ready!** | **~6 min** |

---

## ✅ **Checklist**

- [ ] Opened Colab
- [ ] Created 3 cells
- [ ] Ran Cell 1 → Waited
- [ ] Ran Cell 2 → Waited
- [ ] Got ngrok token
- [ ] Ran Cell 3 → Pasted token
- [ ] Copied URL
- [ ] Updated Render `LLM_ENDPOINT`
- [ ] Kept Colab tab open

---

**Total Time:** 6 minutes  
**Cost:** $0 (free)  
**Difficulty:** Copy & Paste ✅

🎉 **Done!**

