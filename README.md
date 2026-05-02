# Prime Petroleum – Full Setup Guide

## Project Structure

```
prime_petroleum_backend/       ← FastAPI Python backend
prime_petroleum_flutter/       ← Flutter Android app
```

---

## PART 1: BACKEND SETUP

### Step 1 – Install Python (3.11+)
Download from https://python.org/downloads/

### Step 2 – Install dependencies
```bash
cd prime_petroleum_backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install pydantic-settings   # Required for config
```

### Step 3 – Set up Supabase (free)
1. Go to https://supabase.com and create a free account
2. Create a new project (choose a region close to your users)
3. Go to **SQL Editor** → **New Query**
4. Paste the entire contents of `supabase_schema.sql` and click **Run**
5. Go to **Project Settings** → **API**
6. Copy: Project URL, anon/public key, and service_role key

### Step 4 – Get Gemini API key (free)
1. Go to https://aistudio.google.com/app/apikey
2. Click **Create API Key**
3. Copy the key

### Step 5 – Get YouTube Data API key (free)
1. Go to https://console.cloud.google.com
2. Create a new project called "Prime Petroleum"
3. Go to **APIs & Services** → **Enable APIs**
4. Search for "YouTube Data API v3" and enable it
5. Go to **Credentials** → **Create Credentials** → **API Key**
6. Copy the key

### Step 6 – Configure environment
```bash
cp .env.example .env
```
Edit `.env` and fill in all your keys:
```
SUPABASE_URL=https://xxxx.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-role-key
GEMINI_API_KEY=your-gemini-key
YOUTUBE_API_KEY=your-youtube-key
JWT_SECRET=any-long-random-string-min-32-chars
```

### Step 7 – Run the backend
```bash
uvicorn main:app --reload --port 8000
```

Visit http://localhost:8000/docs to see and test all endpoints.

---

## PART 2: DEPLOY BACKEND TO RENDER (free hosting)

### Step 1 – Push code to GitHub
```bash
git init
git add .
git commit -m "Initial Prime Petroleum backend"
git remote add origin https://github.com/YOUR_USERNAME/prime-petroleum-backend
git push -u origin main
```

### Step 2 – Deploy on Render
1. Go to https://render.com and create a free account
2. Click **New** → **Web Service**
3. Connect your GitHub repository
4. Configure:
   - **Name**: prime-petroleum-api
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add all your environment variables (same as your .env file)
6. Click **Create Web Service**

Your API will be live at: `https://prime-petroleum-api.onrender.com`

> **Note**: Free tier sleeps after 15 minutes of inactivity.
> To keep it awake, sign up at https://cron-job.org (free) and create
> a job that pings `https://your-app.onrender.com/health` every 10 minutes.

---

## PART 3: FLUTTER APP SETUP

### Step 1 – Install Flutter
1. Download Flutter SDK: https://flutter.dev/docs/get-started/install/
2. Install Android Studio: https://developer.android.com/studio
3. Run `flutter doctor` to verify setup

### Step 2 – Configure the app
```bash
cd prime_petroleum_flutter
cp .env.example .env
```

Edit `.env`:
```
# For local development (Android emulator):
API_BASE_URL=http://10.0.2.2:8000

# For production (your Render URL):
# API_BASE_URL=https://prime-petroleum-api.onrender.com
```

### Step 3 – Install dependencies
```bash
flutter pub get
```

### Step 4 – Add Google Fonts asset
The app uses Montserrat via the `google_fonts` package which downloads automatically.
Ensure you have internet on first run.

### Step 5 – Create assets folder
```bash
mkdir -p assets/images
```

### Step 6 – Run the app
```bash
# Start an Android emulator from Android Studio, then:
flutter run

# Or build an APK:
flutter build apk --release
# APK will be at: build/app/outputs/flutter-apk/app-release.apk
```

---

## API ENDPOINTS REFERENCE

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /auth/register | Create account |
| POST | /auth/login | Login |
| GET | /education/videos/search?q=... | Search YouTube videos |
| GET | /education/videos/recommended | Recommended videos |
| POST | /education/chat | AI tutor chat |
| POST | /education/document/qa | Upload PDF + ask question |
| POST | /business/chat | AI business advisor |
| POST | /business/document/qa | Upload business doc + Q&A |
| GET | /business/companies | List companies |
| POST | /business/companies | Register company |
| POST | /simulation/run | Run reservoir simulation |
| GET | /simulation/presets | Get pre-built scenarios |
| GET | /health | Health check (for keep-alive) |

---

## SIMULATION ENGINE

The simulation uses a **finite-difference two-phase (oil-water) Darcy flow solver**
written entirely in NumPy/Python. No MATLAB or CMG licence required.

Physics implemented:
- Corey relative permeability correlations
- Buckley-Leverett fractional flow theory
- 1-D upwind finite-difference transport
- CFL-stable adaptive time-stepping
- Recovery factor and breakthrough detection

Results returned to Flutter:
- Time-series oil production and water cut (rendered as line charts via fl_chart)
- Final pressure and water saturation 2D maps (rendered as colour heatmaps)

---

## FREE SERVICES USED

| Service | Purpose | Free Limit |
|---------|---------|------------|
| Supabase | Database + Auth + Storage | 500MB / 1GB |
| Render.com | Backend hosting | 750hrs/month |
| Google Gemini API | AI chat agents | 1M tokens/day |
| YouTube Data API v3 | Video search | 10,000 units/day |
| Firebase FCM | Push notifications (optional) | Unlimited |
| cron-job.org | Keep backend awake | Free |
