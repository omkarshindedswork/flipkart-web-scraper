# ============================================================
# ✅ LOAD ENV FIRST
# ============================================================

from dotenv import load_dotenv
load_dotenv()

import os
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from bs4 import BeautifulSoup
import requests
import re
from pymongo import MongoClient, errors
from datetime import datetime

# ✅ FORCE UTF-8 OUTPUT (FIXES ₹ ERROR)
import sys
sys.stdout.reconfigure(encoding='utf-8')


# ============================================================
# ✅ APP SETUP
# ============================================================

app = Flask(__name__)
CORS(app)

FLIPKART_SEARCH = "https://www.flipkart.com/search"

# ✅ FIX JSON UNICODE ISSUE
app.config['JSON_AS_ASCII'] = False


# ============================================================
# ✅ MONGODB CONNECTION (FINAL FIX)
# ============================================================

print("DEBUG MONGODB_URI =", os.getenv("MONGODB_URI"))

MONGODB_URI = os.getenv("MONGODB_URI")

if MONGODB_URI is None:
    print("[WARN] MONGODB_URI not set. Database disabled.")
    mongo_client = None
    db = None
else:
    try:
        mongo_client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        mongo_client.admin.command("ping")
        db = mongo_client.get_database()
        print("[INFO] Connected to MongoDB:", db.name)
    except errors.PyMongoError as e:
        print("[ERROR] MongoDB connection failed:", e)
        mongo_client = None
        db = None


def save_products_to_db(products, query):
    if db is None:
        print("[WARN] DB not configured. Skipping save.")
        return

    col = db.get_collection("products")

    for p in products:
        try:
            if not p.get("product_link"):
                continue

            col.update_one(
                {"product_link": p["product_link"]},
                {
                    "$set": {
                        "product_name": p.get("product_name"),
                        "rating": p.get("rating"),
                        "price": p.get("price"),
                        "description": p.get("description"),
                        "product_link": p.get("product_link"),
                        "search_query": query,
                        "last_scraped": datetime.utcnow()
                    }
                },
                upsert=True
            )
        except Exception as e:
            print("[ERROR] DB save failed:", str(e))


# ============================================================
# ✅ UTILITY
# ============================================================

def extract_rating(text):
    try:
        match = re.search(r"(\d+(?:\.\d+)?)", str(text))
        return float(match.group(1)) if match else 0
    except:
        return 0


# ============================================================
# ✅ FINAL SCRAPER (₹ SAFE)
# ============================================================

def scrape_flipkart(query, max_products=10):
    print(f"\n[SCRAPING] Query: {query}")
    results = []

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.google.com/"
    }

    try:
        res = requests.get(
            FLIPKART_SEARCH,
            params={"q": query},
            headers=headers,
            timeout=12
        )

        print("[INFO] Search Status:", res.status_code)

        if res.status_code != 200:
            return results

        soup = BeautifulSoup(res.text, "html.parser")

        product_cards = soup.select("div.lvJbLV.col-12-12")
        print(f"[INFO] Product cards found: {len(product_cards)}")

        for card in product_cards:
            if len(results) >= max_products:
                break

            try:
                name_elem = card.select_one("div.RG5Slk")
                if not name_elem:
                    continue

                product_name = name_elem.get_text(strip=True)

                rating_elem = card.select_one("div.MKiFS6")
                rating = extract_rating(rating_elem.get_text(strip=True)) if rating_elem else 0

                price_elem = card.select_one("div.hZ3P6w.DeU9vF")
                price = price_elem.get_text(strip=True) if price_elem else "Not Available"

                desc_parent = card.select_one("div.CMXw7N")
                desc_items = desc_parent.select("li.DTBslk") if desc_parent else []
                description = (
                    " | ".join(li.get_text(strip=True) for li in desc_items)
                    if desc_items else "No description available"
                )

                link_elem = card.select_one("a.k7wcnx") or card.select_one("a[href*='/p/']")
                if link_elem and link_elem.get("href"):
                    href = link_elem.get("href")
                    product_link = (
                        href if href.startswith("http")
                        else "https://www.flipkart.com" + href.split("?")[0]
                    )
                else:
                    product_link = None

                results.append({
                    "product_name": product_name,
                    "rating": rating,
                    "price": price,
                    "description": description,
                    "product_link": product_link
                })

                # ✅ SAFE PRINT (₹ WON'T CRASH)
                print("[SUCCESS]", product_name)

            except Exception as e:
                print("[ERROR] Parse failed:", str(e))
                continue

        print(f"[DONE] Total products scraped: {len(results)}")

    except Exception as e:
        print("[ERROR] Scraping crash:", str(e))

    return results


# ============================================================
# ✅ ROUTES
# ============================================================

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/search", methods=["POST"])
def search():
    try:
        data = request.get_json()
        query = data.get("query", "").strip()
        max_products = int(data.get("max_reviews", 10))

        if not query:
            return jsonify({"success": False, "error": "Query required"}), 400

        products = scrape_flipkart(query, max_products)

        save_products_to_db(products, query)

        return jsonify({
            "success": True,
            "query": query,
            "products": products,
            "total": len(products)
        })

    except Exception as e:
        print("[ERROR] API Error:", str(e))
        return jsonify({"success": False, "error": "Internal server error"}), 500


@app.route("/api/saved", methods=["GET"])
def get_saved():
    try:
        if db is None:
            return jsonify({"success": False, "error": "DB not connected"}), 500

        col = db.get_collection("products")
        items = list(col.find({}, {"_id": 0}).sort("last_scraped", -1).limit(100))

        return jsonify({"success": True, "count": len(items), "items": items})

    except Exception as e:
        print("[ERROR] Fetch saved:", str(e))
        return jsonify({"success": False, "error": "DB read error"}), 500


# ============================================================
# ✅ SERVER START
# ============================================================

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("FlipScrape + MongoDB Starting...")
    print("Open: http://localhost:5000")
    print("=" * 60 + "\n")
    app.run(host="0.0.0.0", port=5000, debug=False)
