# ⚡ Quick Start Guide

## 🚀 **Run Locally in 3 Steps**

### Step 1: Backend
```bash
cd apps/api
npm install
npm run seed
npm start
```
**Running at:** http://localhost:3001

### Step 2: Frontend
```bash
# New terminal
cd apps/storefront
npm install
npm run dev
```
**Running at:** http://localhost:5173

### Step 3: Test
- **Login:** `demouser@example.com`
- **Try AI Chat:** Ask "What is your return policy?"
- **Track Order:** View your 3 orders

---

## 🌐 **Deploy to Production**

### Push to GitHub
```bash
git init
git add .
git commit -m "Week 5 MVP"
git remote add origin https://github.com/avesoftwarahmad/ahmad-Store.git
git push -u origin main
```

### Deploy Backend (Render)
1. Go to: https://render.com/dashboard
2. New+ → Web Service
3. Connect GitHub repo
4. Root Directory: `apps/api`
5. Build: `npm install`
6. Start: `npm start`
7. Add Environment Variables (see DEPLOYMENT_SETUP.md)

### Deploy Frontend (Vercel)
1. Go to: https://vercel.com/new
2. Import `ahmad-Store` repo
3. Root Directory: `apps/storefront`
4. Framework: Vite
5. Environment Variable: `VITE_API_URL=https://your-api.onrender.com/api`

---

## 📝 **Environment Variables**

### Backend (.env)
```bash
MONGODB_URI=mongodb+srv://chatgptahmad79_db_user:qLH8mqHMyQDF45gU@cluster0.trgvsly.mongodb.net/
PORT=3001
NODE_ENV=development
CORS_ORIGINS=http://localhost:5173
LLM_ENDPOINT=
```

### Frontend (.env)
```bash
VITE_API_URL=http://localhost:3001/api
```

---

## ✅ **Test Credentials**
- **Email:** `demouser@example.com`
- **Password:** Not required
- **Orders:** 3 pre-created orders

---

**Full deployment guide:** See `DEPLOYMENT_SETUP.md`

