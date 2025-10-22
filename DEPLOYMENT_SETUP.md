# 🚀 Complete Deployment Guide - Render & Vercel

## ✅ **Quick Summary**

- **Backend:** Render.com (Node.js service)
- **Frontend:** Vercel (React/Vite)
- **Database:** MongoDB Atlas (already configured)
- **LLM:** Local DistilGPT2 (automatic fallback system)

---

## 📋 **Prerequisites**

1. ✅ GitHub account
2. ✅ Render.com account (free)
3. ✅ Vercel account (free)
4. ✅ MongoDB Atlas URI (you already have it)

---

## 🔧 **Step 1: Test Locally First**

### Backend (Terminal 1):
```bash
cd apps/api
npm install
npm run seed     # First time only - seeds database
npm start        # Runs on http://localhost:3001
```

**Expected Output:**
```
🤖 Local LLM module loaded
✅ MongoDB connected to database
🚀 Server running on http://localhost:3001
```

### Frontend (Terminal 2):
```bash
cd apps/storefront
npm install
npm run dev      # Runs on http://localhost:5173
```

**Test:**
1. Open http://localhost:5173
2. Login with: `demouser@example.com`
3. Test AI chat
4. Test order tracking

---

## 🌐 **Step 2: Deploy Backend to Render**

### 2.1 Push to GitHub
```bash
git init
git add .
git commit -m "Week 5 MVP - Ready for deployment"
git branch -M main
git remote add origin https://github.com/avesoftwarahmad/ahmad-Store.git
git push -u origin main
```

### 2.2 Create Render Service

1. **Go to:** https://render.com/dashboard
2. **Click:** "New +" → "Web Service"
3. **Connect GitHub:** Select `ahmad-Store` repository
4. **Configure:**

| Setting | Value |
|---------|-------|
| Name | `ahmad-store-api` |
| Region | Frankfurt (or closest) |
| Branch | `main` |
| Root Directory | `apps/api` |
| Environment | `Node` |
| Build Command | `npm install` |
| Start Command | `npm start` |
| Instance Type | `Free` |

### 2.3 Environment Variables (Render)

Click **"Environment"** tab and add:

```bash
# Required
MONGODB_URI=mongodb+srv://chatgptahmad79_db_user:qLH8mqHMyQDF45gU@cluster0.trgvsly.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0

PORT=3001

NODE_ENV=production

# CORS - Add your Vercel URL after frontend deployment
CORS_ORIGINS=https://your-app.vercel.app,http://localhost:5173

# Optional - External LLM endpoint (leave empty to use local LLM)
LLM_ENDPOINT=
```

### 2.4 Deploy
1. Click **"Create Web Service"**
2. Wait 3-5 minutes for deployment
3. Your API will be at: `https://ahmad-store-api.onrender.com`

### 2.5 Test Backend
```bash
curl https://ahmad-store-api.onrender.com/api/health
```

**Expected:**
```json
{
  "status": "healthy",
  "timestamp": "2025-10-23T..."
}
```

---

## 🎨 **Step 3: Deploy Frontend to Vercel**

### 3.1 Install Vercel CLI (Optional)
```bash
npm install -g vercel
```

### 3.2 Deploy via Vercel Dashboard

1. **Go to:** https://vercel.com/new
2. **Import Git Repository:** Select `ahmad-Store`
3. **Configure:**

| Setting | Value |
|---------|-------|
| Framework Preset | `Vite` |
| Root Directory | `apps/storefront` |
| Build Command | `npm run build` |
| Output Directory | `dist` |
| Install Command | `npm install` |

### 3.3 Environment Variables (Vercel)

Add in **"Environment Variables"** section:

```bash
VITE_API_URL=https://ahmad-store-api.onrender.com/api
```

### 3.4 Deploy
1. Click **"Deploy"**
2. Wait 2-3 minutes
3. Your app will be at: `https://ahmad-store-xxx.vercel.app`

### 3.5 Update CORS in Render

Go back to Render → Environment Variables:
```bash
CORS_ORIGINS=https://ahmad-store-xxx.vercel.app,http://localhost:5173
```

Click **"Save Changes"** (Render will auto-redeploy)

---

## 🤖 **Step 4: LLM Configuration**

### **Automatic LLM System** (Already Implemented!)

Your backend has a **3-tier LLM system**:

```
1. Local LLM (DistilGPT2)     → Primary, always available
2. External LLM (optional)     → If LLM_ENDPOINT is set
3. Smart Fallback              → Predefined natural responses
```

### **Option A: Local LLM Only (Recommended for Free Tier)**

**Render Environment:**
```bash
LLM_ENDPOINT=
# Leave empty - uses local DistilGPT2 model
```

**Pros:**
- ✅ Works immediately
- ✅ No external dependencies
- ✅ Fast responses (~200-500ms)
- ✅ No additional costs
- ✅ Reliable

**Cons:**
- ⚠️ Uses ~200MB RAM (Render free tier has 512MB)
- ⚠️ First request slower (~10s model load)

### **Option B: External LLM (Optional)**

If you want to use Colab + ngrok:

1. **Open your Week 3 Colab notebook**
2. **Add this endpoint:**
```python
@app.route('/generate', methods=['POST'])
def generate():
    prompt = request.json.get('prompt')
    max_tokens = request.json.get('max_tokens', 500)
    
    response = model.generate(prompt, max_new_tokens=max_tokens)
    
    return jsonify({"text": response})
```

3. **Start ngrok in Colab:**
```python
from pyngrok import ngrok
public_url = ngrok.connect(5000)
print(f"LLM Endpoint: {public_url}/generate")
```

4. **Update Render Environment:**
```bash
LLM_ENDPOINT=https://xxxx-xxx.ngrok-free.app
```

**System will use:** External LLM → Local LLM → Fallback

---

## 📊 **Render Configuration Files**

### render.yaml (Root of repository)
```yaml
services:
  - type: web
    name: ahmad-store-api
    env: node
    region: frankfurt
    plan: free
    buildCommand: cd apps/api && npm install
    startCommand: cd apps/api && npm start
    envVars:
      - key: MONGODB_URI
        sync: false
      - key: PORT
        value: 3001
      - key: NODE_ENV
        value: production
      - key: CORS_ORIGINS
        sync: false
      - key: LLM_ENDPOINT
        value: ""
```

---

## 🎯 **Vercel Configuration**

### vercel.json (in apps/storefront/)
```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "devCommand": "npm run dev",
  "framework": "vite",
  "installCommand": "npm install",
  "rewrites": [
    {
      "source": "/(.*)",
      "destination": "/index.html"
    }
  ]
}
```

---

## ✅ **Final Checklist**

### Backend (Render)
- [ ] Repository pushed to GitHub
- [ ] Render service created
- [ ] Environment variables set
- [ ] MongoDB URI configured
- [ ] CORS origins set
- [ ] Deployment successful
- [ ] `/api/health` returns 200

### Frontend (Vercel)
- [ ] Vercel project created
- [ ] Root directory set to `apps/storefront`
- [ ] `VITE_API_URL` environment variable set
- [ ] Build successful
- [ ] Site loads correctly
- [ ] Can login with test user

### Testing
- [ ] AI assistant works
- [ ] Order tracking works (SSE)
- [ ] Admin dashboard loads
- [ ] Product search works
- [ ] All API endpoints respond

---

## 🐛 **Troubleshooting**

### Issue 1: Render Build Fails
**Check:**
- Root directory is `apps/api`
- Build command is `npm install`
- Start command is `npm start`

**Solution:**
```bash
# In Render dashboard:
Root Directory: apps/api
Build Command: npm install
Start Command: npm start
```

### Issue 2: Frontend Can't Connect to Backend
**Check CORS:**
```bash
# Render Environment Variables:
CORS_ORIGINS=https://your-vercel-app.vercel.app
```

### Issue 3: MongoDB Connection Fails
**Check:**
1. MongoDB Atlas → Network Access → IP: `0.0.0.0/0`
2. Environment variable `MONGODB_URI` is correct
3. No extra spaces in connection string

### Issue 4: Local LLM Out of Memory
**Render Free Tier:** 512MB RAM
**Local LLM:** Uses ~200MB

**Solution:**
- Use external LLM endpoint instead
- Or rely on smart fallback (no LLM needed)

### Issue 5: Vercel Build Fails
**Check:**
- Root directory: `apps/storefront`
- Framework: `Vite`
- Build command: `npm run build`
- Output directory: `dist`

---

## 📝 **Environment Variables Summary**

### Render (Backend)
```bash
MONGODB_URI=mongodb+srv://...
PORT=3001
NODE_ENV=production
CORS_ORIGINS=https://your-app.vercel.app
LLM_ENDPOINT=              # Leave empty for local LLM
```

### Vercel (Frontend)
```bash
VITE_API_URL=https://ahmad-store-api.onrender.com/api
```

---

## 🚀 **Deployment URLs**

After deployment, your app will be available at:

- **Frontend:** `https://ahmad-store-xxx.vercel.app`
- **Backend API:** `https://ahmad-store-api.onrender.com`
- **API Health:** `https://ahmad-store-api.onrender.com/api/health`
- **Admin Dashboard:** `https://ahmad-store-xxx.vercel.app/admin`

---

## 🎉 **Success Criteria**

Your deployment is successful when:

1. ✅ Frontend loads at Vercel URL
2. ✅ Can login with `demouser@example.com`
3. ✅ AI assistant responds to queries
4. ✅ Order tracking shows live updates
5. ✅ Admin dashboard displays metrics
6. ✅ All API endpoints return 200

---

## 📊 **Performance Expectations**

### Render Free Tier
- **Cold start:** 30-60 seconds (first request after 15min idle)
- **Warm requests:** 200-500ms
- **LLM first load:** ~10 seconds
- **LLM subsequent:** ~200-500ms

### Vercel Free Tier
- **Build time:** 2-3 minutes
- **Page load:** < 2 seconds
- **Serverless functions:** Not used (API on Render)

---

## 💰 **Cost: $0/month**

All services use **free tiers:**
- ✅ Render: Free (512MB RAM, sleeps after 15min idle)
- ✅ Vercel: Free (100GB bandwidth/month)
- ✅ MongoDB Atlas: Free (512MB storage)
- ✅ Local LLM: Free (no external costs)

**Total monthly cost: $0** 🎉

---

## 📞 **Support**

If deployment fails:
1. Check Render logs: Dashboard → Logs
2. Check Vercel logs: Dashboard → Deployments → View Logs
3. Test API directly: `curl https://your-api.onrender.com/api/health`
4. Check CORS settings
5. Verify environment variables

---

**Status:** ✅ Ready to Deploy  
**Estimated Time:** 15-20 minutes  
**Difficulty:** Easy  
**Cost:** $0/month

