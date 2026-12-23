import sqlite3
import json
import time
import plotly.express as px
import pandas as pd


def get_data_for_analysis():
    """Get all data as a DataFrame for graphs"""
    conn = sqlite3.connect("products.db")
    df = pd.read_sql_query("SELECT * FROM products", conn)
    conn.close()
    return df


def generate_graphs():
    """Generate 4 graphs using Plotly"""
    df = get_data_for_analysis()

    if df.empty:
        return []

    graphs = []

    # Graph 1: Price Distribution (Histogram)
    fig1 = px.histogram(df, x="price", nbins=30, title="Price Distribution",
                        labels={"price": "Price (£)", "count": "Number of Products"})
    graphs.append(("Price Distribution", fig1))

    # Graph 2: Category Distribution (Pie)
    if "category" in df.columns:
        cat_counts = df["category"].value_counts().reset_index()
        cat_counts.columns = ["Category", "Count"]
        fig2 = px.pie(cat_counts, names="Category", values="Count", title="Category Distribution")
        graphs.append(("Category Pie Chart", fig2))

    # Graph 3: Rating vs Price (Scatter)
    fig3 = px.scatter(df, x="price", y="rating", title="Rating vs Price",
                      labels={"price": "Price (£)", "rating": "Rating (1-5)"})
    graphs.append(("Rating vs Price", fig3))

    # Graph 4: Top 10 Most Expensive (Bar)
    top10 = df.nlargest(10, "price")[["title", "price"]].rename(
        columns={"title": "Product", "price": "Price (£)"}
    )
    fig4 = px.bar(top10, x="Price (£)", y="Product", orientation="h",
                  title="Top 10 Most Expensive")
    graphs.append(("Top 10 Expensive", fig4))

    return graphs


def ask_ai_question(question):
    """Ask Gemini a question about the dataset"""
    from dotenv import load_dotenv
    load_dotenv()
    from google import genai

    client = genai.Client()

    df = get_data_for_analysis()
    if df.empty:
        return "No data found. Run fetch first."

    # Build context for AI
    total = len(df)
    avg_price = df["price"].mean()
    min_price = df["price"].min()
    max_price = df["price"].max()
    avg_rating = df["rating"].mean()

    cat_counts = df["category"].value_counts().to_dict() if "category" in df.columns else {}

    top5 = df.nlargest(5, "price")[["title", "price"]].to_dict("records")
    cheap5 = df.nsmallest(5, "price")[["title", "price"]].to_dict("records")

    context = f"""DATASET SUMMARY:
- Total products: {total}
- Price range: £{min_price:.2f} to £{max_price:.2f}
- Average price: £{avg_price:.2f}
- Average rating: {avg_rating:.1f}/5
- Categories: {json.dumps(cat_counts)}
- Top 5 expensive: {json.dumps(top5)}
- Top 5 cheapest: {json.dumps(cheap5)}

USER QUESTION: {question}

Answer the question using ONLY the data above. Be specific with numbers. Keep answer under 100 words."""

    try:
        response = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=context
        )
        return response.output_text
    except Exception as e:
        return f"Error: {str(e)}"   