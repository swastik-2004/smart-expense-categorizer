

# ==============================================
# 💰 Smart Expense Categorizer Dashboard (v3)
# ==============================================

import streamlit as st
import pandas as pd
import plotly.express as px
from src.categorizer import predict_category

# === PAGE CONFIG ===
st.set_page_config(
    page_title="Smart Expense Categorizer",
    page_icon="💸",
    layout="wide",
)

st.title("💰 Smart Expense Categorizer")
st.caption("Analyze and categorize your expenses automatically using AI 🧠")

st.markdown("---")

# === SIDEBAR ===
st.sidebar.header("🧾 Input Options")
mode = st.sidebar.radio("Choose Input Type:", ["Manual Entry", "Upload CSV"])

st.sidebar.info(
    """
    **CSV Format Example:**
    ```
    Date,Transaction Description,Amount,Type
    2024-01-02,uber cab ride to airport,250,Expense
    2024-01-03,zomato lunch order,340,Expense
    ```
    """
)

# === MAIN CONTENT ===
# === MANUAL MODE (HYBRID + PERSISTENT VERSION) ===
if mode == "Manual Entry":
    st.subheader("✍️ Enter Transaction Descriptions (with Optional Amounts)")

    st.markdown("💡 You can type just the descriptions, or add approximate amounts for more realistic analytics.")
    user_input = st.text_area("Enter one transaction per line:", key="manual_text_area")

    # Store descriptions in session state
    if "descriptions" not in st.session_state:
        st.session_state.descriptions = []
    if "amounts" not in st.session_state:
        st.session_state.amounts = []

    if user_input.strip():
        st.session_state.descriptions = [x.strip() for x in user_input.split("\n") if x.strip()]

        st.markdown("### 💵 Optional: Add Amounts for Each Transaction")
        st.caption("Leave blank to auto-generate realistic amounts.")

        new_amounts = []
        for i, desc in enumerate(st.session_state.descriptions):
            amt = st.number_input(
                f"Amount for '{desc[:40]}...'",
                min_value=0.0,
                step=100.0,
                key=f"amount_{i}",
                value=st.session_state.amounts[i] if len(st.session_state.amounts) > i else 0.0
            )
            new_amounts.append(amt)
        st.session_state.amounts = new_amounts

    if st.button("Predict Categories"):
        if not user_input.strip():
            st.warning("Please enter at least one transaction description.")
        else:
            # Use the session-stored data
            df_pred = pd.DataFrame({
                "Transaction Description": st.session_state.descriptions,
                "Amount": st.session_state.amounts
            })

            # Fill in missing (0.0) amounts
            df_pred["Amount"] = df_pred.apply(
                lambda x: round(abs(hash(x["Transaction Description"])) % 5000 / 1.2, 2)
                if x["Amount"] == 0 else x["Amount"],
                axis=1
            )

            # Predict categories
            predictions = predict_category(df_pred["Transaction Description"].tolist())
            df_pred["Predicted Category"] = [p[1] for p in predictions]

            # Store results in session
            st.session_state.pred_df = df_pred

    # === Show Results (if they exist) ===
    if "pred_df" in st.session_state:
        df_pred = st.session_state.pred_df
        st.success("✅ Predictions complete!")
        st.dataframe(df_pred, use_container_width=True)

        # === Spending Summary ===
        st.markdown("---")
        st.subheader("📊 Spending Summary & Insights")

        summary = (
            df_pred.groupby("Predicted Category")["Amount"]
            .sum()
            .sort_values(ascending=False)
            .reset_index()
        )

        st.write("### 💵 Total Spending per Category")
        st.dataframe(summary, use_container_width=True)

        fig_bar = px.bar(
            summary,
            x="Predicted Category",
            y="Amount",
            text_auto=True,
            title="Expense Breakdown by Category",
            color="Predicted Category"
        )
        st.plotly_chart(fig_bar, use_container_width=True)

        # === Top 3 Categories ===
        top3 = summary.head(3)
        st.markdown("### 🏆 Top 3 Spending Categories")
        cols = st.columns(3)
        for i, (cat, amt) in enumerate(zip(top3["Predicted Category"], top3["Amount"])):
            with cols[i]:
                st.metric(label=f"{cat.title()}", value=f"₹{amt:,.2f}")

        # === 💡 SMART INSIGHTS PANEL ===
        st.markdown("---")
        st.subheader("💡 Smart Insights & Financial Health Check")

        total_spending = summary["Amount"].sum()
        insights = []

        # 1️⃣ Check for high fixed expenses
        rent = summary.loc[summary["Predicted Category"].str.contains("rent", case=False, na=False), "Amount"].sum()
        if rent > 0.25 * total_spending:
            insights.append(f"⚠️ Your rent makes up **{round((rent / total_spending) * 100, 1)}%** of total spending — consider optimizing fixed costs.")

        # 2️⃣ Check food overspending
        food = summary.loc[summary["Predicted Category"].str.contains("food", case=False, na=False), "Amount"].sum()
        if food > 0.15 * total_spending:
            insights.append(f"🍕 You spent about **{round((food / total_spending) * 100, 1)}%** on Food & Drinks — try tracking dining or delivery expenses.")

        # 3️⃣ Health spending insight
        health = summary.loc[summary["Predicted Category"].str.contains("health", case=False, na=False), "Amount"].sum()
        if health > 0.10 * total_spending:
            insights.append(f"💪 Health & Fitness spending is **{round((health / total_spending) * 100, 1)}%** — that’s a solid investment in well-being!")

        # 4️⃣ Check utilities or recurring payments
        utilities = summary.loc[summary["Predicted Category"].str.contains("utilities", case=False, na=False), "Amount"].sum()
        if utilities > 0.20 * total_spending:
            insights.append(f"💡 Utilities and bills take up **{round((utilities / total_spending) * 100, 1)}%** — consider reviewing recurring subscriptions.")

        # 5️⃣ Income vs Expenses check
        if "salary" in summary["Predicted Category"].values:
            income = summary.loc[summary["Predicted Category"].str.contains("salary", case=False), "Amount"].sum()
            expense = total_spending - income
            if income > expense:
                diff = income - expense
                insights.append(f"✅ Great job! Your income exceeds your total expenses by ₹{int(diff):,}. Keep saving!")
            else:
                diff = expense - income
                insights.append(f"⚠️ Your expenses exceed your income by ₹{int(diff):,}. Review high-cost categories.")

        # 6️⃣ Investment health
        investment = summary.loc[summary["Predicted Category"].str.contains("invest", case=False, na=False), "Amount"].sum()
        if investment > 0.10 * total_spending:
            insights.append(f"📈 You invested **{round((investment / total_spending) * 100, 1)}%** of your money — excellent for long-term growth!")

        # Display insights
        if insights:
            for tip in insights:
                st.write(tip)
        else:
            st.info("📊 No major anomalies detected. Spending looks balanced this month!")
elif mode == "Upload CSV":
    st.subheader("📂 Upload Transaction CSV")
    uploaded_file = st.file_uploader("Upload your transactions file (.csv)", type=["csv"])

    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            if "Transaction Description" not in df.columns:
                st.error("❌ CSV must contain a 'Transaction Description' column.")
            else:
                st.success("✅ File uploaded successfully!")
                st.write("Preview of your data:")
                st.dataframe(df.head())

                if st.button("Categorize Transactions"):
                    descriptions = df["Transaction Description"].astype(str).tolist()
                    predictions = predict_category(descriptions)
                    df_pred = pd.DataFrame(predictions, columns=["Transaction Description", "Predicted Category"])
                    df_final = pd.concat([df, df_pred["Predicted Category"]], axis=1)

                    st.success("✅ Categorization complete!")
                    st.dataframe(df_final.head(), use_container_width=True)

                    # === 🧾 SPENDING SUMMARY ===
                    st.markdown("---")
                    st.subheader("📊 Spending Summary & Insights")

                    if "Amount" in df_final.columns:
                        summary = (
                            df_final.groupby("Predicted Category")["Amount"]
                            .sum()
                            .sort_values(ascending=False)
                            .reset_index()
                        )

                        st.write("### 💵 Total Spending per Category")
                        st.dataframe(summary, use_container_width=True)

                        fig_bar = px.bar(
                            summary,
                            x="Predicted Category",
                            y="Amount",
                            text_auto=True,
                            title="Expense Breakdown by Category",
                            color="Predicted Category"
                        )
                        st.plotly_chart(fig_bar, use_container_width=True)

                        # === Top 3 ===
                        top3 = summary.head(3)
                        st.markdown("### 🏆 Top 3 Spending Categories")
                        cols = st.columns(3)
                        for i, (cat, amt) in enumerate(zip(top3["Predicted Category"], top3["Amount"])):
                            with cols[i]:
                                st.metric(label=f"{cat.title()}", value=f"₹{amt:,.2f}")

                        # === 📅 Monthly Trends ===
                        st.markdown("---")
                        st.subheader("📅 Monthly Spending Trends")

                        if "Date" in df_final.columns:
                            df_final["Date"] = pd.to_datetime(df_final["Date"], errors="coerce")
                            df_final["Month"] = df_final["Date"].dt.to_period("M")
                            df_final = df_final.dropna(subset=["Month"])

                            monthly_summary = (
                                df_final.groupby(["Month", "Predicted Category"])["Amount"]
                                .sum()
                                .reset_index()
                            )

                            if not monthly_summary.empty:
                                fig_trend = px.line(
                                    monthly_summary,
                                    x="Month",
                                    y="Amount",
                                    color="Predicted Category",
                                    markers=True,
                                    title="Monthly Spending Trends by Category",
                                )
                                fig_trend.update_traces(mode="lines+markers")
                                st.plotly_chart(fig_trend, use_container_width=True)

                                total_monthly = (
                                    df_final.groupby("Month")["Amount"]
                                    .sum()
                                    .reset_index()
                                    .sort_values("Month")
                                )

                                st.write("### 💵 Total Spending per Month")
                                fig_total = px.bar(
                                    total_monthly,
                                    x="Month",
                                    y="Amount",
                                    text_auto=True,
                                    title="Overall Monthly Spending",
                                    color="Amount",
                                    color_continuous_scale="Viridis"
                                )
                                st.plotly_chart(fig_total, use_container_width=True)

                                # === 💬 AI-LIKE MONTHLY INSIGHTS ===
                                st.markdown("---")
                                st.subheader("💬 Monthly Change Insights")

                                try:
                                    total_monthly = total_monthly.sort_values("Month")
                                    if len(total_monthly) >= 2:
                                        latest_month = total_monthly.iloc[-1]
                                        prev_month = total_monthly.iloc[-2]
                                        change = ((latest_month["Amount"] - prev_month["Amount"]) / prev_month["Amount"]) * 100

                                        if change > 5:
                                            st.warning(f"📈 Your total spending **increased by {change:.1f}%** compared to last month ({prev_month['Month']} → {latest_month['Month']}).")
                                        elif change < -5:
                                            st.success(f"📉 Your total spending **decreased by {abs(change):.1f}%** compared to last month — great job managing expenses!")
                                        else:
                                            st.info("💡 Your overall spending remained stable this month.")

                                        # === Category-level change detection ===
                                        df_final["Month"] = df_final["Month"].astype(str)
                                        latest_data = df_final[df_final["Month"] == str(latest_month["Month"])]
                                        prev_data = df_final[df_final["Month"] == str(prev_month["Month"])]

                                        latest_cat = latest_data.groupby("Predicted Category")["Amount"].sum()
                                        prev_cat = prev_data.groupby("Predicted Category")["Amount"].sum()

                                        cat_changes = []
                                        for cat in latest_cat.index:
                                            if cat in prev_cat.index:
                                                diff = latest_cat[cat] - prev_cat[cat]
                                                pct = (diff / prev_cat[cat]) * 100 if prev_cat[cat] != 0 else 0
                                                cat_changes.append((cat, pct))

                                        cat_changes = sorted(cat_changes, key=lambda x: abs(x[1]), reverse=True)

                                        st.markdown("### 🔍 Category Highlights")
                                        for cat, pct in cat_changes[:4]:
                                            if pct > 10:
                                                st.warning(f"⚠️ Spending on **{cat.title()}** increased by {pct:.1f}% compared to last month.")
                                            elif pct < -10:
                                                st.success(f"✅ Spending on **{cat.title()}** decreased by {abs(pct):.1f}% — nice improvement.")
                                            else:
                                                st.info(f"💡 Spending on **{cat.title()}** stayed relatively stable.")
                                    else:
                                        st.info("📊 Not enough monthly data to generate insights (need at least 2 months).")
                                except Exception as e:
                                    st.error(f"⚠️ Unable to compute insights: {e}")

                            else:
                                st.info("📊 Not enough date data to generate monthly trends.")
                        else:
                            st.warning("⚠️ No 'Date' column found in your CSV. Monthly trend analysis unavailable.")

                        # === Download Option ===
                        csv = df_final.to_csv(index=False).encode("utf-8")
                        st.download_button(
                            "📥 Download Categorized CSV",
                            data=csv,
                            file_name="categorized_expenses.csv",
                            mime="text/csv",
                        )
                    else:
                        st.warning("⚠️ No 'Amount' column found in CSV. Spending summary unavailable.")
        except Exception as e:
            st.error(f"⚠️ Error processing file: {e}")



st.markdown("---")
st.caption("Built with ❤️ using Streamlit, MPNet embeddings, and Logistic Regression.")












