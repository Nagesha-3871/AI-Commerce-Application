import sqlite3
import streamlit as st
import pandas as pd
import subprocess
import sys
import os

st.set_page_config(page_title="Product Crawler", page_icon="🛒", layout="wide")

# ============================================
# HEADER
# ============================================
st.title("🛒 Product Crawler")
st.caption("Fetch → AI Analyze → Dashboard")

# Action buttons
col1, col2, col3 = st.columns([2, 2, 1])
with col1:
    if st.button("🔄 Fetch Data", use_container_width=True):
        with st.spinner("Fetching 1000 products..."):
            subprocess.run([sys.executable, "main.py", "fetch"])
        st.success("Data fetched!")
        st.rerun()

with col2:
    if st.button("🤖 Run AI Analysis", use_container_width=True):
        with st.spinner("Running AI categorization..."):
            subprocess.run([sys.executable, "main.py", "analyze"])
        st.success("AI Analysis complete!")
        st.rerun()

with col3:
    if st.button("📥 Download CSV", use_container_width=True):
        conn = sqlite3.connect("products.db")
        df = pd.read_sql_query("SELECT * FROM products", conn)
        conn.close()
        if not df.empty:
            st.download_button(
                "⬇️ Save to Local",
                df.to_csv(index=False).encode(),
                "products_data.csv",
                "text/csv",
                use_container_width=True
            )
        else:
            st.warning("No data to download.")

st.write("")
st.write("---")

# ============================================
# 3 TABS
# ============================================
tab1, tab2, tab3 = st.tabs(["📦 Raw Data", "🤖 AI Analysis", "📊 Dashboard"])

# ============================================
# TAB 1: RAW DATA (5 per row grid)
# ============================================
with tab1:
    st.subheader("Raw Data Collection")
    st.caption("All fetched products in a grid (5 per row)")

    conn = sqlite3.connect("products.db")
    cursor = conn.cursor()

    # Filters
    col1, col2 = st.columns(2)
    with col1:
        search = st.text_input("Search title...")
    with col2:
        cursor.execute("SELECT DISTINCT category FROM products")
        cats = [r[0] for r in cursor.fetchall()]
        category = st.selectbox("Filter by category", ["All"] + cats)

    query = "SELECT title, price, rating, image_url, category FROM products"
    params = []
    if search:
        query += " WHERE title LIKE ?"
        params.append(f"%{search}%")
    if category != "All":
        if search:
            query += " AND category = ?"
        else:
            query += " WHERE category = ?"
        params.append(category)
    query += " ORDER BY id"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    st.write(f"**Total: {len(rows)} products**")

    if not rows:
        st.info("No data. Click 'Fetch Data' above.")
    else:
        # 5 per row grid
        for i in range(0, len(rows), 5):
            batch = rows[i:i+5]
            cols = st.columns(5)
            for j, (title, price, rating, image_url, cat) in enumerate(batch):
                with cols[j]:
                    if image_url:
                        st.image(image_url, width=100)
                    st.markdown(f"**{title[:25]}**")
                    st.markdown(f"£{price} | {'⭐'*rating}")
                    st.caption(cat)
                    st.write("")

# ============================================
# TAB 2: AI ANALYSIS (Graphs + Chat)
# ============================================
with tab2:
    st.subheader("AI Data Analysis")
    st.caption("Click 'Run AI Analysis' above to categorize. Then view graphs and ask questions.")

    from analyze import generate_graphs, ask_ai_question

    # --- Graphs ---
    graphs = generate_graphs()

    if not graphs:
        st.info("No data. Fetch data first.")
    else:
        st.write("**Generated Graphs:**")
        for title, fig in graphs:
            st.plotly_chart(fig, use_container_width=True)

    st.write("---")

    # --- AI Chat ---
    st.subheader("💬 Ask About Your Data")
    st.caption("Ask any question about the dataset")

    # Chat history
    if "chat" not in st.session_state:
        st.session_state.chat = []

    # Show previous messages
    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["text"])

    # New question
    user_q = st.chat_input("Ask about your data... (e.g., 'What is the average price?')")

    if user_q:
        st.session_state.chat.append({"role": "user", "text": user_q})
        with st.chat_message("user"):
            st.markdown(user_q)

        with st.chat_message("assistant"):
            st.write("Thinking...")
            answer = ask_ai_question(user_q)
            st.write(answer)

        st.session_state.chat.append({"role": "assistant", "text": answer})

# ============================================
# TAB 3: DASHBOARD (Important Only)
# ============================================
with tab3:
    st.subheader("Dashboard — Key Metrics")

    conn = sqlite3.connect("products.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*), AVG(price), MIN(price), MAX(price), AVG(rating) FROM products")
    result = cursor.fetchone()

    if not result or result[0] == 0:
        st.info("No data. Fetch data first.")
    else:
        total, avg_p, min_p, max_p, avg_r = result

        # Key metrics
        s1, s2, s3, s4, s5 = st.columns(5)
        s1.metric("Total", total)
        s2.metric("Avg Price", f"£{avg_p:.2f}")
        s3.metric("Min", f"£{min_p:.2f}")
        s4.metric("Max", f"£{max_p:.2f}")
        s5.metric("Avg Rating", f"{avg_r:.1f} ⭐")

        st.write("")

        # Category breakdown
        cursor.execute("SELECT category, COUNT(*) FROM products GROUP BY category ORDER BY COUNT(*) DESC")
        cat_data = cursor.fetchall()

        if cat_data:
            col1, col2 = st.columns(2)
            with col1:
                st.write("**Category Breakdown:**")
                for cat, count in cat_data:
                    pct = (count / total) * 100
                    st.markdown(f"- **{cat}**: {count} ({pct:.1f}%)")
            with col2:
                st.write("**Price Range:**")
                st.markdown(f"- Budget (< £40): {cursor.execute('SELECT COUNT(*) FROM products WHERE price < 40').fetchone()[0]}")
                st.markdown(f"- Mid (£40-60): {cursor.execute('SELECT COUNT(*) FROM products WHERE price BETWEEN 40 AND 60').fetchone()[0]}")
                st.markdown(f"- Premium (> £60): {cursor.execute('SELECT COUNT(*) FROM products WHERE price > 60').fetchone()[0]}")

        conn.close()

        st.write("")
        st.write("---")

        # Download (always available here too)
        conn = sqlite3.connect("products.db")
        df = pd.read_sql_query("SELECT * FROM products", conn)
        conn.close()
        st.download_button(
            "📥 Download All Data (CSV)",
            df.to_csv(index=False).encode(),
            "products_data.csv",
            "text/csv",
            use_container_width=True
        )   