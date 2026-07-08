# WorkWave

A job aggregator that pulls listings from major Indian and global job boards using the [JSearch API](https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch) (via RapidAPI), with a Python/Flask backend and vanilla HTML/CSS/JS frontend.

## Setup

1. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate   # on Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Your RapidAPI key is already set in `.env`. Make sure you're **subscribed to the JSearch API** (not Alpha Vantage) on RapidAPI:
   - Go to https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch
   - Click "Subscribe to Test" and pick the free/basic plan
   - The same account-level key in `.env` will work once subscribed

4. Run the app:
   ```bash
   python app.py
   ```

5. Open http://127.0.0.1:5000 in your browser.

## Project structure

```
workwave/
├── app.py                 # Flask backend + /api/jobs endpoint
├── requirements.txt
├── .env                   # holds RAPIDAPI_KEY (not committed to git)
├── .gitignore
├── templates/
│   └── index.html
└── static/
    ├── css/style.css
    └── js/script.js
```

## Setting up Google & Facebook sign-in

WorkWave supports "Sign in with Google" and "Sign in with Facebook", but each requires you to create a free developer app to get credentials. Neither Google nor Facebook allow this to be automated — it has to be done through their consoles.

### Google

1. Go to https://console.cloud.google.com/ and create a new project (or use an existing one).
2. Go to **APIs & Services > OAuth consent screen**. Choose "External", fill in app name (WorkWave), your email, and save.
3. Go to **APIs & Services > Credentials > Create Credentials > OAuth client ID**.
4. Application type: **Web application**.
5. Under **Authorized redirect URIs**, add:
   ```
   http://127.0.0.1:5000/auth/google/callback
   ```
6. Click Create. Copy the **Client ID** and **Client Secret** into `.env`:
   ```
   GOOGLE_CLIENT_ID=your-client-id-here
   GOOGLE_CLIENT_SECRET=your-client-secret-here
   ```

### Facebook

1. Go to https://developers.facebook.com/apps and click **Create App**.
2. Choose "Consumer" as the app type, give it a name (WorkWave).
3. In the app dashboard, add the **Facebook Login** product.
4. Go to **Facebook Login > Settings**, and under **Valid OAuth Redirect URIs**, add:
   ```
   http://127.0.0.1:5000/auth/facebook/callback
   ```
5. Go to **Settings > Basic** to find your **App ID** and **App Secret**. Copy them into `.env`:
   ```
   FACEBOOK_CLIENT_ID=your-app-id-here
   FACEBOOK_CLIENT_SECRET=your-app-secret-here
   ```
6. While the app is in "Development" mode, only you (and test users you add under **Roles > Test Users**) can log in. To let the public sign in, you'll need to submit the app for Facebook's App Review — not required for now while you're building.

### Also required either way

Set a real random string for session signing in `.env`:
```
FLASK_SECRET_KEY=any-long-random-string-here
```

Once both are filled in, restart `python app.py` and the "Sign in with Google/Facebook" buttons in the nav bar will work.



- **Rotate your key**: since this key was shared in chat/screenshots, regenerate it from your RapidAPI dashboard (App > Security) once things are working, and update `.env`.
- **Next steps**: add pagination controls, save/bookmark jobs (localStorage or a small DB), filter by salary range, and deploy (Render/Railway both have simple free tiers for Flask apps).

## Deploying WorkWave online (Render)

This gets you a real public URL like `workwave.onrender.com`.

### 1. Push your code to GitHub

If you don't already have a GitHub account, create one at github.com — it's free.

1. Create a new repository (e.g. `workwave`) at github.com/new — Private is fine, Render works with either.
2. From inside your `D:\workwave\workwave` folder, run:
   ```cmd
   git init
   git add .
   git commit -m "Initial WorkWave commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/workwave.git
   git push -u origin main
   ```
   (If `git` isn't installed, download it from git-scm.com first.)

   Because `.env` is listed in `.gitignore`, your API keys and secrets will **not** be pushed to GitHub — that's intentional and important.

### 2. Create the Render service

1. Go to **render.com**, sign up (you can sign in with GitHub directly)
2. Click **New + → Web Service**
3. Connect your GitHub account, select the `workwave` repository
4. Fill in:
   - **Name**: `workwave` (this becomes part of your URL)
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: Free
5. Under **Environment Variables**, add each of these manually (copy the values straight from your local `.env` file):
   ```
   RAPIDAPI_KEY
   FLASK_SECRET_KEY
   GOOGLE_CLIENT_ID
   GOOGLE_CLIENT_SECRET
   FACEBOOK_CLIENT_ID
   FACEBOOK_CLIENT_SECRET
   ```
6. Click **Create Web Service** — Render will build and deploy it, takes a few minutes. When it's done you'll get a live URL like:
   ```
   https://workwave.onrender.com
   ```

### 3. Update your OAuth redirect URIs to the live URL

Your Google and Facebook apps currently only know about `localhost`. Add the production URL too.

**Google** — console.cloud.google.com → your project → APIs & Services → Credentials → click your OAuth client → under Authorized redirect URIs, click **+ Add URI**:
```
https://workwave.onrender.com/auth/google/callback
```
Save. (Keep the `localhost` one too — useful for local testing later.)

**Facebook** — developers.facebook.com/apps → your app → Facebook Login → Settings → Valid OAuth Redirect URIs, add:
```
https://workwave.onrender.com/auth/facebook/callback
```
Save Changes.

### 4. Test it

Open `https://workwave.onrender.com`, try a job search, and try both sign-in buttons.

**Note on Render's free tier**: the free instance "sleeps" after 15 minutes of no traffic, so the first request after inactivity can take 30-60 seconds to wake back up. Normal for free tier — a paid instance removes this.
