# 💰 Smart Expense Categorizer

An **AI-powered personal finance dashboard** built with **Streamlit**, capable of automatically categorizing expenses, analyzing spending trends, and generating intelligent financial insights.

---

## 🚀 Features

### 🧠 AI-Powered Categorization
- Uses **MPNet embeddings** + **Logistic Regression** to classify transaction descriptions.
- Handles phrases like:
"uber ride to airport" ➜ travel
"zomato dinner order" ➜ food_and_drink
"salary credited from company" ➜ salary


### 🧾 Hybrid Input Modes
- **Manual Mode:** Enter transactions and optionally specify amounts.
- **CSV Upload Mode:** Upload real bank/expense data for full analytics.

### 💸 Smart Spending Insights
- Detects overspending, balanced habits, and financial health.
- Provides human-like insights such as:
> ⚠️ Your rent makes up 28.5% of total spending — consider optimizing fixed costs.  
> 🍕 You spent about 17% on Food & Drinks — review dining or delivery expenses.

### 📊 Interactive Dashboards
- Category-wise breakdown  
- Monthly spending trends (line & bar charts)  
- Top 3 spending categories with live metrics  

## 🧱 Tech Stack

| Layer | Technology |
|--------|-------------|
| **Frontend / App** | [Streamlit](https://streamlit.io/) |
| **Modeling** | SentenceTransformer (MPNet), Scikit-learn |
| **Language** | Python 3.10+ |
| **Visualization** | Plotly Express |
| **ML Integration** | Logistic Regression for text classification |


📈 Future Enhancements

🤖 Integrate OpenAI/Mistral LLM for true conversational insights

💾 Save user sessions & history across logins

📊 Add budget forecasting (using Prophet or ARIMA)

🧩 Build a PWA frontend (React + FastAPI backend)