import requests
from bs4 import BeautifulSoup
import sqlite3
import re
import time


def fetch():
    """Fetch 1000 products and save to SQLite"""

    conn = sqlite3.connect("products.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            price REAL,
            rating INTEGER,
            image_url TEXT,
            category TEXT DEFAULT 'Uncategorized'
        )
    """)
    conn.commit()

    total = 0

    for page in range(1, 51):
        url = f"https://books.toscrape.com/catalogue/page-{page}.html"
        response = requests.get(url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        })
        response.encoding = "utf-8"

        if response.status_code != 200:
            continue

        soup = BeautifulSoup(response.text, "lxml")
        products = soup.find_all("article")

        for product in products:
            title = product.find("h3").find("a")["title"]
            price = float(re.sub(r'[^\d.]', '', product.find("p", class_="price_color").text))

            rating_tag = product.find("p", class_="star-rating")
            rating_class = [c for c in rating_tag["class"] if c != "star-rating"][0]
            rating = {"One":1, "Two":2, "Three":3, "Four":4, "Five":5}.get(rating_class, 0)

            img = product.find("img")
            image_url = ""
            if img:
                image_url = "https://books.toscrape.com/" + (img.get("data-src") or img.get("src", ""))

            cursor.execute(
                "INSERT INTO products (title, price, rating, image_url) VALUES (?, ?, ?, ?)",
                (title, price, rating, image_url)
            )
            total += 1

        print(f"  Page {page}/50 done")
        time.sleep(0.3)

    conn.commit()
    conn.close()
    print(f"\nFetched {total} products.\n")   