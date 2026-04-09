# Marketing Dashboard

A local Python Flask dashboard that pulls live data from **Google Analytics 4**, **Facebook/Meta Ads**, and **Instantly** — all in one clean, dark-themed UI.

![Python](https://img.shields.io/badge/python-3.9+-blue) ![Flask](https://img.shields.io/badge/flask-3.1-green)

---

## Quick Start

```bash
cd marketing-dashboard
pip install -r requirements.txt
cp .env.example .env        # then fill in your keys (see below)
python app.py
```

Open **http://localhost:5000** in your browser. Done.

---

## Project Structure

```
marketing-dashboard/
├── app.py              # Flask server + API integrations
├── requirements.txt    # Python dependencies
├── .env.example        # Template for your API keys
├── .gitignore          # Keeps secrets out of git
├── templates/
│   └── index.html      # Dashboard single-page UI
└── static/
    └── style.css       # Dark-themed styling
```

---

## How to Get Each API Key

### 1. Google Analytics 4 (GA4 Data API)

You need two things: a **service account JSON key file** and your **GA4 Property ID**.

#### Create a Service Account

1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project (or select an existing one).
3. Navigate to **APIs & Services → Library**.
4. Search for **"Google Analytics Data API"** and click **Enable**.
5. Go to **APIs & Services → Credentials**.
6. Click **Create Credentials → Service Account**.
7. Give it a name (e.g. `marketing-dashboard`) and click **Done**.
8. Click on the new service account → **Keys** tab → **Add Key → Create New Key → JSON**.
9. A `.json` file downloads — move it into the `marketing-dashboard/` folder and name it `service-account.json`.

#### Grant Access in GA4

1. Copy the service account email (looks like `name@project.iam.gserviceaccount.com`).
2. Open [Google Analytics](https://analytics.google.com/).
3. Go to **Admin → Property → Property Access Management**.
4. Click **+** → **Add users** → paste the service account email → grant **Viewer** role → click **Add**.

#### Find Your Property ID

1. In Google Analytics, go to **Admin → Property Settings**.
2. The **Property ID** is the numeric ID shown at the top (e.g. `123456789`).

#### Paste into `.env`

```
GA4_KEY_FILE=service-account.json
GA4_PROPERTY_ID=123456789
```

---

### 2. Facebook / Meta Ads (Marketing API)

You need a **long-lived access token** and your **Ad Account ID**.

#### Create a Meta App

1. Go to [Meta for Developers](https://developers.facebook.com/).
2. Click **My Apps → Create App**.
3. Choose **Business** type → give it a name → click **Create**.
4. On the app dashboard, find **Marketing API** and click **Set Up**.

#### Get an Access Token

1. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/).
2. Select your app from the dropdown.
3. Click **Generate Access Token**.
4. Grant the required permissions: `ads_read`, `ads_management`, `read_insights`.
5. Copy the short-lived token shown.

#### Exchange for a Long-Lived Token

Short-lived tokens expire in ~1 hour. To get a 60-day token:

1. Go to [Access Token Debugger](https://developers.facebook.com/tools/debug/accesstoken/).
2. Paste your token and click **Debug**.
3. Click **Extend Access Token** at the bottom.
4. Copy the new long-lived token.

#### Find Your Ad Account ID

1. Open [Meta Business Suite](https://business.facebook.com/).
2. Go to **Settings → Ad Accounts**.
3. Your Ad Account ID is the numeric ID — prefix it with `act_` (e.g. `act_123456789`).

#### Paste into `.env`

```
META_ACCESS_TOKEN=EAABs...your_long_token
META_AD_ACCOUNT_ID=act_123456789
```

---

### 3. Instantly (Email Outreach API)

#### Get Your API Key

1. Log in to [Instantly](https://instantly.ai/).
2. Go to **Settings → Integrations → API**.
3. Your API key is displayed — click **Copy**.

#### Paste into `.env`

```
INSTANTLY_API_KEY=your_instantly_api_key_here
```

---

## .env File — Complete Example

```env
# Google Analytics 4
GA4_KEY_FILE=service-account.json
GA4_PROPERTY_ID=123456789

# Meta / Facebook Ads
META_ACCESS_TOKEN=EAABsbCS...
META_AD_ACCOUNT_ID=act_123456789

# Instantly
INSTANTLY_API_KEY=abc123def456
```

---

## Usage

- **Refresh Data** — click the button in the header to re-fetch all three sources live.
- If a source is not configured, the card shows a friendly error message explaining what to set.
- All data covers the **last 30 days**.
