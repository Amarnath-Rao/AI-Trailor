# 👗 AI Trial Room

A mobile-first virtual try-on web app powered by **Google Gemini AI**.  
Upload a garment (and optionally a person's photo) and get a photorealistic try-on image in seconds.

---

## 🛠 Local Setup

### 1. Clone / download
```bash
git clone https://github.com/YOUR_USERNAME/ai-trial-room.git
cd ai-trial-room
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create your .env file
```bash
cp .env.example .env
# Then edit .env and add your Gemini API key
```

Your `.env` should look like:
```
GEMINI_API_KEY=AIzaSy...your_key_here
APP_PASSWORD=spt
```

Get a Gemini API key at: https://aistudio.google.com/app/apikey

### 5. Run locally
```bash
python app.py
```

Open http://localhost:5000 in your browser (works great in mobile browser too).

---

## 🚀 Deploy to Vercel

### 1. Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/ai-trial-room.git
git push -u origin main
```

### 2. Import project in Vercel
- Go to https://vercel.com/new
- Import your GitHub repository
- Framework preset: **Other**

### 3. Add Environment Variables in Vercel Dashboard
Go to your project → Settings → Environment Variables and add:

| Name | Value |
|------|-------|
| `GEMINI_API_KEY` | Your Gemini API key |
| `APP_PASSWORD` | `spt` (or any password you choose) |

> ⚠️ Do **NOT** set these in `vercel.json` directly — use the dashboard for secrets.

### 4. Update vercel.json (remove env block for Vercel secrets)
After adding secrets via dashboard, simplify `vercel.json` to:
```json
{
  "version": 2,
  "builds": [{ "src": "app.py", "use": "@vercel/python" }],
  "routes": [{ "src": "/(.*)", "dest": "app.py" }]
}
```

### 5. Deploy
Vercel will auto-deploy on every push to `main`.

---

## 🔑 Password Access

The app requires password `spt` before generating.  
To change it, update `APP_PASSWORD` in your `.env` (local) or Vercel environment variables.

---

## 📱 Features

- **Male garments**: Shirt, T-Shirt, Trousers, Nehru Jacket, Sherwani, Kurta, Jacket, Suit, Dhoti
- **Female garments**: Salwar Suit, Saree, Lehenga, Kurti, Dress, Top/Blouse, Palazzo, Anarkali, Skirt
- Upload via **Gallery or Camera**
- Person photo is **optional** — without it, the AI shows a model wearing the garment
- Password-gated to prevent API abuse
- Download generated images

---

## ⚠️ Notes

- Generation takes **15–30 seconds** depending on Gemini API load
- Vercel Hobby plan has a **10-second** serverless timeout — upgrade to **Pro** (60s) for best results
- Image quality depends on Gemini's `gemini-2.0-flash-preview-image-generation` model
- Keep garment photos on **clean/white backgrounds** for best try-on accuracy