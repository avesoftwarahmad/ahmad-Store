# 🚀 **Start Project Locally - Complete Instructions**

## ✅ **Prerequisites Checklist**

Before starting, make sure you have:
- [x] Node.js 18+ installed
- [x] MongoDB URI configured
- [x] npm or pnpm installed

---

## 🎯 **Quick Start (2 Terminals)**

### **Terminal 1: Backend**
```bash
cd apps/api
npm install
npm run seed
npm start
```

**Expected Output:**
```
🤖 Local LLM module loaded
✅ MongoDB connected to database: storeahmad
✅ Database seeded with:
   - 25 products
   - 12 customers
   - 18 orders
🚀 Server running on http://localhost:3001
```

**Test Backend:**
```bash
curl http://localhost:3001/api/health
```

---

### **Terminal 2: Frontend**
```bash
cd apps/storefront
npm install
npm run dev
```

**Expected Output:**
```
VITE v5.x.x  ready in 500 ms

➜  Local:   http://localhost:5173/
➜  Network: use --host to expose
➜  press h + enter to show help
```

**Open Browser:**
http://localhost:5173

---

## 🧪 **Test the Application**

### 1. **Login**
- Email: `demouser@example.com`
- No password required
- Click "Continue"

### 2. **Test AI Assistant**
- Click chat icon (bottom right)
- Try these queries:
  - "What is your return policy?"
  - "Hello"
  - "Show me laptops"
  - "Track order 507f1f77bcf86cd799439011"

### 3. **Test Order Tracking**
- Go to "Orders" page
- Click any order
- Watch live status updates (every 3-5 seconds)

### 4. **Test Admin Dashboard**
- Go to `/admin` or click "Dashboard"
- View metrics, charts, and analytics

---

## 📝 **Environment Files**

### `apps/api/.env`
```bash
MONGODB_URI=mongodb+srv://chatgptahmad79_db_user:qLH8mqHMyQDF45gU@cluster0.trgvsly.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0
PORT=3001
NODE_ENV=development
CORS_ORIGINS=http://localhost:5173
LLM_ENDPOINT=
```

### `apps/storefront/.env`
```bash
VITE_API_URL=http://localhost:3001/api
VITE_ENV=development
```

---

## 🐛 **Troubleshooting**

### Issue 1: MongoDB Connection Fails
```bash
Error: MongoServerError: Authentication failed
```

**Solution:**
1. Check MongoDB Atlas → Network Access
2. Add IP: `0.0.0.0/0` (allow from anywhere)
3. Restart backend

### Issue 2: Port Already in Use
```bash
Error: listen EADDRINUSE: address already in use :::3001
```

**Solution:**
```bash
# Windows
netstat -ano | findstr :3001
taskkill /PID <PID> /F

# Or change port in .env
PORT=3002
```

### Issue 3: npm install fails
```bash
npm ERR! network
```

**Solution:**
```bash
npm cache clean --force
npm install
```

### Issue 4: Frontend can't connect to backend
```bash
Failed to fetch
```

**Solution:**
1. Check backend is running on :3001
2. Check `VITE_API_URL` in `.env`
3. Restart frontend: `npm run dev`

---

## ✅ **Verification Checklist**

Backend is working when:
- [ ] Server starts without errors
- [ ] MongoDB connection successful
- [ ] `/api/health` returns 200
- [ ] `/api/products` returns products list
- [ ] `/api/assistant/chat` responds to queries

Frontend is working when:
- [ ] Vite dev server starts
- [ ] Page loads at localhost:5173
- [ ] Can login with test user
- [ ] AI chat works
- [ ] Order tracking shows live updates

---

## 🎉 **Success!**

When you see:
1. ✅ Backend: "Server running on http://localhost:3001"
2. ✅ Frontend: "Local: http://localhost:5173/"
3. ✅ Can login and use all features

**Your local environment is ready!** 🚀

---

## 📊 **Next Steps**

Once local testing is complete:
1. Read `DEPLOYMENT_SETUP.md` for production deployment
2. Push to GitHub
3. Deploy to Render (backend) and Vercel (frontend)

---

**Estimated Setup Time:** 5-10 minutes  
**Test Account:** `demouser@example.com`  
**Support:** Check logs in terminal for errors

