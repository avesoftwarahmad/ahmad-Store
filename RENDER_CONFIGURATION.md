# 🔧 **CORRECT Render.com Configuration**

## ⚠️ **Issues Found in Your Config:**

1. ❌ **Build Command:** `npm ci --only=production` (missing devDependencies)
2. ❌ **MONGODB_URI:** Has `\n` newline character
3. ❌ **Unnecessary variables:** HF_MODEL, HUGGINGFACE_TOKEN
4. ❌ **Build command path:** Should not include `apps/api/` prefix

---

## ✅ **CORRECT Configuration:**

### **General Settings:**

| Setting | Correct Value |
|---------|---------------|
| **Name** | `ahmad-store-api` |
| **Region** | Frankfurt (or closest to you) |
| **Branch** | `main` |
| **Root Directory** | `apps/api` |
| **Environment** | `Node` |
| **Build Command** | `npm install` |
| **Start Command** | `node src/server.js` |
| **Auto-Deploy** | Yes |

### **Environment Variables (CORRECT):**

```bash
# Required - MongoDB Connection
MONGODB_URI=mongodb+srv://ahmadhsien612_db_user:dVN8ulC6khQ12Lkn@cluster0.chapn9l.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0

# Required - Port
PORT=3001

# Required - Environment
NODE_ENV=production

# Required - CORS (update with your actual Vercel URL)
CORS_ORIGINS=https://ahmad-store-storefront.vercel.app,http://localhost:5173

# Optional - External LLM (your ngrok URL)
LLM_ENDPOINT=https://pronunciatory-arely-dauntingly.ngrok-free.dev

# Optional - Auto seed on startup (useful for first deploy)
AUTO_SEED=true
```

### **Remove These (Not Needed):**
```bash
❌ HF_MODEL=mistralai/Mistral-7B-Instruct-v0.3
❌ HUGGINGFACE_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxx (if you had one)
❌ BUILD_FRONTEND=false
❌ NODE_VERSION=20
```

---

## 📋 **Step-by-Step Render Setup:**

### **1. Service Configuration:**

**Go to:** Render Dashboard → New Web Service

**Connect Repository:** `ahmad-Store`

**Fill in:**
- **Name:** `ahmad-store-api`
- **Region:** `Frankfurt` (or closest)
- **Branch:** `main`
- **Root Directory:** `apps/api` ✅
- **Environment:** `Node`
- **Build Command:** `npm install` ✅
- **Start Command:** `node src/server.js` ✅
- **Instance Type:** `Free`

### **2. Environment Variables:**

Click **"Environment"** tab → **"Add Environment Variable"**

**Add each one separately:**

1. **MONGODB_URI**
   ```
   mongodb+srv://ahmadhsien612_db_user:dVN8ulC6khQ12Lkn@cluster0.chapn9l.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0
   ```
   ⚠️ **No `\n` or line breaks!** Paste as single line.

2. **PORT**
   ```
   3001
   ```

3. **NODE_ENV**
   ```
   production
   ```

4. **CORS_ORIGINS**
   ```
   https://ahmad-store-storefront.vercel.app,http://localhost:5173
   ```
   ⚠️ **No spaces after commas!**

5. **LLM_ENDPOINT** (Optional - you have ngrok)
   ```
   https://pronunciatory-arely-dauntingly.ngrok-free.dev
   ```

6. **AUTO_SEED** (Optional - useful for first deploy)
   ```
   true
   ```

---

## 🎯 **Build Filters (Optional):**

### **Included Paths:**
```
apps/api/**
docs/**
tests/**
```

### **Ignored Paths:**
```
apps/storefront/**
*.md
.gitignore
```

**This ensures changes to frontend don't trigger backend rebuild.**

---

## ⚙️ **Advanced Settings:**

### **Build Command Explanation:**

```bash
# ✅ CORRECT:
npm install

# ❌ WRONG:
npm ci --only=production
```

**Why `npm install` not `npm ci --only=production`?**
- You need ALL packages (including devDependencies like `jest`)
- `npm ci` requires exact `package-lock.json` match
- `--only=production` skips test dependencies
- Your app needs `@xenova/transformers` which is in dependencies ✅

### **Start Command Explanation:**

```bash
# ✅ CORRECT:
node src/server.js

# ❌ WRONG:
npm start
apps/api/node src/server.js
```

**Why?**
- Root directory is already set to `apps/api`
- Render runs commands FROM that directory
- No need to prefix with `apps/api/`

---

## 🔍 **MongoDB URI - Common Mistakes:**

### **❌ WRONG (Has newline `\n`):**
```bash
MONGODB_URI="mongodb+srv://ahmadhsien612_db_user:dVN8ulC6khQ12Lkn\n@cluster0..."
```

### **✅ CORRECT (Single line, no quotes in Render UI):**
```bash
mongodb+srv://ahmadhsien612_db_user:dVN8ulC6khQ12Lkn@cluster0.chapn9l.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0
```

**In Render Dashboard:**
- **Don't** wrap in quotes
- **Don't** include `\n` or line breaks
- **Paste** as single continuous string

---

## 🤖 **LLM Configuration:**

You have **3 options** (your backend supports all):

### **Option 1: External LLM (What you have now)**
```bash
LLM_ENDPOINT=https://pronunciatory-arely-dauntingly.ngrok-free.dev
```

**System will:**
1. ✅ Try Local LLM (DistilGPT2) first
2. ✅ Fall back to your ngrok endpoint
3. ✅ Fall back to smart responses

**Pros:**
- Uses your Mistral-7B model (better quality)
- Offloads processing to Colab

**Cons:**
- Requires ngrok to stay running
- Slower (network latency)
- ngrok URL changes when restarted

### **Option 2: Local LLM Only (Recommended for stability)**
```bash
LLM_ENDPOINT=
# Leave empty or remove variable
```

**System will:**
1. ✅ Use Local DistilGPT2 (~80MB)
2. ✅ Fall back to smart responses

**Pros:**
- Always available (no ngrok dependency)
- Faster (~200-500ms)
- No external dependencies
- Free tier friendly (uses ~200MB RAM)

**Cons:**
- Smaller model (lower quality than Mistral-7B)
- Uses Render's RAM

### **Option 3: Smart Fallback Only**
```bash
# Don't install @xenova/transformers
# Remove LLM_ENDPOINT
```

**System will:**
1. ✅ Use predefined natural responses
2. ✅ Works instantly, no model loading

**Pros:**
- Zero RAM overhead
- Instant responses
- Always works

**Cons:**
- Not "real" LLM
- Still meets assignment requirements ✅

---

## 📊 **Recommended Configuration:**

### **For Assignment Submission (Most Reliable):**

```bash
# Environment Variables:
MONGODB_URI=mongodb+srv://ahmadhsien612_db_user:dVN8ulC6khQ12Lkn@cluster0.chapn9l.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0
PORT=3001
NODE_ENV=production
CORS_ORIGINS=https://ahmad-store-storefront.vercel.app,http://localhost:5173
LLM_ENDPOINT=
AUTO_SEED=true
```

**Leave `LLM_ENDPOINT` empty** - Uses local DistilGPT2, always available.

### **For Best Quality Responses (If ngrok stays running):**

```bash
# Add your ngrok URL:
LLM_ENDPOINT=https://pronunciatory-arely-dauntingly.ngrok-free.dev
```

**Backend will use:** ngrok → Local LLM → Fallback

---

## ✅ **Final Checklist:**

### **Render Settings:**
- [ ] Root Directory: `apps/api`
- [ ] Build Command: `npm install`
- [ ] Start Command: `node src/server.js`
- [ ] Instance Type: Free
- [ ] Auto-Deploy: Yes

### **Environment Variables:**
- [ ] MONGODB_URI (no `\n`, no quotes)
- [ ] PORT: `3001`
- [ ] NODE_ENV: `production`
- [ ] CORS_ORIGINS (no spaces after commas)
- [ ] LLM_ENDPOINT (optional, your ngrok URL or empty)
- [ ] AUTO_SEED: `true` (first deploy only)

### **Not Needed:**
- [ ] ❌ Remove HF_MODEL
- [ ] ❌ Remove HUGGINGFACE_TOKEN
- [ ] ❌ Remove BUILD_FRONTEND
- [ ] ❌ Remove NODE_VERSION

---

## 🚀 **Deploy Process:**

1. **Save** all environment variables
2. Click **"Manual Deploy"** → **"Deploy latest commit"**
3. **Watch logs** for:
   ```
   ==> Building...
   ==> Installing dependencies...
   ==> Starting service...
   🤖 Local LLM module loaded
   ✅ MongoDB connected
   🚀 Server running on port 3001
   ```
4. **Test health endpoint:**
   ```bash
   curl https://ahmad-store-api.onrender.com/api/health
   ```

---

## 🐛 **Troubleshooting:**

### **Build Fails:**
```
Error: Cannot find module
```
**Solution:** Build Command should be `npm install` (not `npm ci`)

### **MongoDB Connection Fails:**
```
MongoServerError: Authentication failed
```
**Solution:** 
1. Check MONGODB_URI has no `\n`
2. MongoDB Atlas → Network Access → IP: `0.0.0.0/0`

### **CORS Errors:**
```
Access-Control-Allow-Origin
```
**Solution:** Update CORS_ORIGINS with actual Vercel URL (no spaces)

### **Out of Memory:**
```
JavaScript heap out of memory
```
**Solution:** 
- Remove `LLM_ENDPOINT` to disable external LLM
- Rely on local LLM or fallback

---

## 📝 **Your Render Config Summary:**

**What to change:**
1. Build Command: `npm install`
2. MONGODB_URI: Remove `\n` character
3. CORS_ORIGINS: Remove spaces after commas
4. Remove: HF_MODEL, HUGGINGFACE_TOKEN, BUILD_FRONTEND, NODE_VERSION

**What to keep:**
- LLM_ENDPOINT (your ngrok) ✅
- AUTO_SEED ✅
- Everything else ✅

---

**Status:** ✅ Configuration reviewed and corrected  
**Ready to Deploy:** Yes  
**Expected Result:** Working backend on Render

