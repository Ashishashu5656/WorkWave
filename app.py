import os
import requests
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from dotenv import load_dotenv
from authlib.integrations.flask_client import OAuth
from werkzeug.middleware.proxy_fix import ProxyFix

load_dotenv()

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-only-insecure-key")

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = "jsearch.p.rapidapi.com"
JSEARCH_URL = "https://jsearch.p.rapidapi.com/search-v2"

oauth = OAuth(app)

oauth.register(
    name="google",
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)

oauth.register(
    name="facebook",
    client_id=os.getenv("FACEBOOK_CLIENT_ID"),
    client_secret=os.getenv("FACEBOOK_CLIENT_SECRET"),
    access_token_url="https://graph.facebook.com/v19.0/oauth/access_token",
    authorize_url="https://www.facebook.com/v19.0/dialog/oauth",
    api_base_url="https://graph.facebook.com/v19.0/",
    client_kwargs={"scope": "public_profile"},
)


@app.route("/")
def index():
    return render_template("index.html", user=session.get("user"))


@app.route("/login/<provider>")
def login(provider):
    if provider not in ("google", "facebook"):
        return "Unknown provider", 404
    redirect_uri = url_for("auth_callback", provider=provider, _external=True)
    return oauth.create_client(provider).authorize_redirect(redirect_uri)


@app.route("/auth/<provider>/callback")
def auth_callback(provider):
    if provider not in ("google", "facebook"):
        return "Unknown provider", 404

    client = oauth.create_client(provider)
    token = client.authorize_access_token()

    if provider == "google":
        profile = token.get("userinfo") or client.userinfo()
        user = {
            "name": profile.get("name"),
            "email": profile.get("email"),
            "picture": profile.get("picture"),
            "provider": "google",
        }
    else:  # facebook
        resp = client.get("me?fields=id,name,picture")
        profile = resp.json()
        user = {
            "name": profile.get("name"),
            "email": None,
            "picture": (profile.get("picture") or {}).get("data", {}).get("url"),
            "provider": "facebook",
        }

    session["user"] = user
    return redirect(url_for("index"))


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("index"))


@app.route("/api/jobs")
def get_jobs():
    """
    Query params supported:
      query      - e.g. "Data Analyst in Lucknow" (required)
      page       - default 1
      num_pages  - default 1
      remote_jobs_only - "true"/"false"
      employment_types - e.g. "FULLTIME,CONTRACTOR"
      date_posted - "all", "today", "3days", "week", "month"
    """
    query = request.args.get("query", "").strip()
    if not query:
        return jsonify({"error": "Missing required 'query' parameter."}), 400

    if not RAPIDAPI_KEY:
        return jsonify({"error": "Server is missing RAPIDAPI_KEY configuration."}), 500

    params = {
        "query": query,
        "country": request.args.get("country", "in"),
        "num_pages": request.args.get("num_pages", "1"),
        "date_posted": request.args.get("date_posted", "all"),
    }

    # search-v2 uses cursor-based pagination instead of a page number
    if request.args.get("cursor"):
        params["cursor"] = request.args.get("cursor")

    if request.args.get("remote_jobs_only"):
        params["remote_jobs_only"] = request.args.get("remote_jobs_only")
    if request.args.get("employment_types"):
        params["employment_types"] = request.args.get("employment_types")

    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": RAPIDAPI_HOST,
    }

    try:
        resp = requests.get(JSEARCH_URL, headers=headers, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except requests.exceptions.HTTPError as e:
        return jsonify({"error": f"JSearch API error: {e}"}), resp.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Request failed: {e}"}), 502

    raw = data.get("data", [])
    if isinstance(raw, dict):
        jobs = raw.get("jobs") or raw.get("results") or []
    else:
        jobs = raw

    simplified = [
        {
            "title": job.get("job_title"),
            "company": job.get("employer_name"),
            "company_logo": job.get("employer_logo"),
            "location": ", ".join(
                filter(None, [job.get("job_city"), job.get("job_state"), job.get("job_country")])
            ),
            "is_remote": job.get("job_is_remote"),
            "employment_type": job.get("job_employment_type"),
            "posted_at": job.get("job_posted_at_datetime_utc"),
            "description": (job.get("job_description") or "")[:400],
            "apply_link": job.get("job_apply_link"),
            "salary_min": job.get("job_min_salary"),
            "salary_max": job.get("job_max_salary"),
            "salary_currency": job.get("job_salary_currency"),
        }
        for job in jobs
    ]

    return jsonify({"count": len(simplified), "results": simplified})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
