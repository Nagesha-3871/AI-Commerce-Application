import sys
import subprocess
import os


def run_fetch():
    from fetch import fetch
    fetch()


def run_analyze():
    """Categorize with AI"""
    from dotenv import load_dotenv
    load_dotenv()
    from google import genai
    import sqlite3
    import re
    import json
    import time

    client = genai.Client()

    conn = sqlite3.connect("products.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, title FROM products WHERE category = 'Uncategorized'")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("All categorized already.")
        return

    max_batches = 25
    total_batches = min(max_batches, (len(rows) + 19) // 20)
    print(f"Categorizing {total_batches * 20} products...")

    for i in range(0, total_batches * 20, 20):
        batch = rows[i:i+20]
        titles = [f"{j+1}. {title}" for j, (_, title) in enumerate(batch)]
        titles_text = "\n".join(titles)

        for attempt in range(3):
            try:
                response = client.interactions.create(
                    model="gemini-3.5-flash-lite",
                    input=f"""Categorize each book into ONE: Fiction, Non-Fiction, Poetry, Biography, History, Science, Technology, Self-Help, Children, Other
Return ONLY JSON: [{{"id": 1, "category": "Fiction"}}, ...]
Titles:
{titles_text}"""
                )
                text = response.output_text
                match = re.search(r'\[.*\]', text, re.DOTALL)
                if match:
                    results = json.loads(match.group())
                    conn = sqlite3.connect("products.db")
                    cur = conn.cursor()
                    for item in results:
                        cur.execute("UPDATE products SET category = ? WHERE id = ?", (item["category"], item["id"]))
                    conn.commit()
                    conn.close()
                break
            except Exception:
                if attempt < 2:
                    time.sleep(5)

        print(f"  Batch {i//20 + 1}/{total_batches} done")
        time.sleep(1)

    print("Done.\n")


def run_dashboard():
    print("\n🚀 Dashboard: http://localhost:8501\n")
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])


if __name__ == "__main__":
    if len(sys.argv) > 1:
        cmd = sys.argv[1]

        if cmd == "fetch":
            run_fetch()
        elif cmd == "analyze":
            run_analyze()
        elif cmd == "dashboard":
            run_dashboard()
        elif cmd == "all":
            run_fetch()
            run_analyze()
            run_dashboard()
        elif cmd == "reset":
            if os.path.exists("products.db"):
                os.remove("products.db")
                print("Database cleared.")
            else:
                print("No database found.")
        else:
            print("Usage: python main.py [fetch|analyze|dashboard|all|reset]")
    else:
        run_dashboard()   