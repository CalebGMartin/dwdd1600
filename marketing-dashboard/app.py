"""Marketing Dashboard — Flask app pulling live data from GA4, Meta Ads, and Instantly."""

import os
from datetime import datetime, timedelta

import requests as http_requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template

load_dotenv()

app = Flask(__name__)

# ─── Configuration ───────────────────────────────────────────────────────────

GA4_KEY_FILE = os.getenv("GA4_KEY_FILE", "service-account.json")
GA4_PROPERTY_ID = os.getenv("GA4_PROPERTY_ID", "")

META_ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN", "")
META_AD_ACCOUNT_ID = os.getenv("META_AD_ACCOUNT_ID", "")

INSTANTLY_API_KEY = os.getenv("INSTANTLY_API_KEY", "")


# ─── GA4 ─────────────────────────────────────────────────────────────────────

def fetch_ga4_data():
    """Fetch sessions, users, bounce rate, and top 5 pages from GA4 Data API."""
    if not GA4_PROPERTY_ID or not os.path.exists(GA4_KEY_FILE):
        return {"error": "GA4 not configured — set GA4_PROPERTY_ID and provide the service-account JSON key file."}

    try:
        from google.analytics.data_v1beta import BetaAnalyticsDataClient
        from google.analytics.data_v1beta.types import (
            DateRange,
            Dimension,
            Metric,
            RunReportRequest,
        )

        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = GA4_KEY_FILE
        client = BetaAnalyticsDataClient()

        today = datetime.today().strftime("%Y-%m-%d")
        thirty_days_ago = (datetime.today() - timedelta(days=30)).strftime("%Y-%m-%d")

        # ── Summary metrics ──
        summary_request = RunReportRequest(
            property=f"properties/{GA4_PROPERTY_ID}",
            date_ranges=[DateRange(start_date=thirty_days_ago, end_date=today)],
            metrics=[
                Metric(name="sessions"),
                Metric(name="totalUsers"),
                Metric(name="bounceRate"),
            ],
        )
        summary = client.run_report(summary_request)
        row = summary.rows[0] if summary.rows else None
        sessions = int(row.metric_values[0].value) if row else 0
        users = int(row.metric_values[1].value) if row else 0
        bounce_raw = float(row.metric_values[2].value) if row else 0
        bounce_rate = round(bounce_raw * 100, 2) if bounce_raw < 1 else round(bounce_raw, 2)

        # ── Top 5 pages ──
        pages_request = RunReportRequest(
            property=f"properties/{GA4_PROPERTY_ID}",
            date_ranges=[DateRange(start_date=thirty_days_ago, end_date=today)],
            dimensions=[Dimension(name="pagePath")],
            metrics=[Metric(name="screenPageViews")],
            limit=5,
        )
        pages_response = client.run_report(pages_request)
        top_pages = [
            {"page": r.dimension_values[0].value, "views": int(r.metric_values[0].value)}
            for r in pages_response.rows
        ]

        return {
            "sessions": f"{sessions:,}",
            "users": f"{users:,}",
            "bounce_rate": f"{bounce_rate}%",
            "top_pages": top_pages,
        }
    except Exception as exc:
        return {"error": f"GA4 error: {exc}"}


# ─── Meta / Facebook Ads ─────────────────────────────────────────────────────

def fetch_meta_data():
    """Fetch spend, impressions, clicks, CTR, and ROAS from the Meta Marketing API."""
    if not META_ACCESS_TOKEN or not META_AD_ACCOUNT_ID:
        return {"error": "Meta Ads not configured — set META_ACCESS_TOKEN and META_AD_ACCOUNT_ID."}

    try:
        from facebook_business.adobjects.adaccount import AdAccount
        from facebook_business.api import FacebookAdsApi

        FacebookAdsApi.init(access_token=META_ACCESS_TOKEN)
        account = AdAccount(META_AD_ACCOUNT_ID)

        today = datetime.today().strftime("%Y-%m-%d")
        thirty_days_ago = (datetime.today() - timedelta(days=30)).strftime("%Y-%m-%d")

        params = {
            "time_range": {"since": thirty_days_ago, "until": today},
            "fields": [
                "spend",
                "impressions",
                "clicks",
                "ctr",
                "purchase_roas",
            ],
        }
        insights = account.get_insights(params=params)
        row = insights[0] if insights else {}

        spend = float(row.get("spend", 0))
        impressions = int(row.get("impressions", 0))
        clicks = int(row.get("clicks", 0))
        ctr = float(row.get("ctr", 0))
        roas_list = row.get("purchase_roas", [])
        roas = float(roas_list[0]["value"]) if roas_list else 0.0

        return {
            "spend": f"${spend:,.2f}",
            "impressions": f"{impressions:,}",
            "clicks": f"{clicks:,}",
            "ctr": f"{ctr:.2f}%",
            "roas": f"{roas:.2f}x",
        }
    except Exception as exc:
        return {"error": f"Meta Ads error: {exc}"}


# ─── Instantly ────────────────────────────────────────────────────────────────

def fetch_instantly_data():
    """Fetch email-sent count, open rate, reply rate, and positive replies from Instantly."""
    if not INSTANTLY_API_KEY:
        return {"error": "Instantly not configured — set INSTANTLY_API_KEY."}

    try:
        base = "https://api.instantly.ai/api/v1"
        headers = {"Authorization": f"Bearer {INSTANTLY_API_KEY}"}

        # Fetch campaign analytics summary
        resp = http_requests.get(
            f"{base}/analytics/campaign/summary",
            headers=headers,
            params={"api_key": INSTANTLY_API_KEY},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()

        sent = int(data.get("total_emails_sent", 0))
        opened = int(data.get("emails_opened", 0))
        replied = int(data.get("emails_replied", 0))
        positive = int(data.get("positive_replies", 0))

        open_rate = round((opened / sent) * 100, 2) if sent else 0
        reply_rate = round((replied / sent) * 100, 2) if sent else 0

        return {
            "emails_sent": f"{sent:,}",
            "open_rate": f"{open_rate}%",
            "reply_rate": f"{reply_rate}%",
            "positive_replies": f"{positive:,}",
        }
    except Exception as exc:
        return {"error": f"Instantly error: {exc}"}


# ─── Routes ──────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/data")
def api_data():
    return jsonify(
        ga4=fetch_ga4_data(),
        meta=fetch_meta_data(),
        instantly=fetch_instantly_data(),
    )


# ─── Entry point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, port=5000)
