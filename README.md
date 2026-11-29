📉 Customer Churn Analysis & Dashboard

An end-to-end analysis of e-commerce customer data to find which behaviours and customer groups are linked to churn, with an interactive Streamlit dashboard for exploring the results.

Show Image Show Image Show Image Show Image

🎯 Business Problem

Losing customers is expensive. This project answers:

What is the overall churn rate?
Which age groups and countries churn the most?
How does inactivity relate to churn?
Which high-value customers are at risk but have not churned yet?
📊 Key Findings
Overall churn rate is 8.9% (715 of 8,000 customers).
Customers inactive for 180+ days churn at 43.0%, versus 7.2% for active customers.
Churned customers place fewer orders, give fewer reviews and spend less.
55 high-value customers are inactive but not yet churned.
About 77% of churners were still recently active, so inactivity alone is not enough to predict churn.

Recommendation: Target customers nearing 180 days of inactivity with win-back offers, starting with the 55 high-value customers at risk.

🖥️ Dashboard Features
Sidebar filters: country, age group, age range, spend range, inactivity threshold, high-value percentile
KPI cards: customers, churned, churn rate, inactive churn rate, high-value at risk
Overview: churn donut, churn by country, churn by age and age group
Behaviour: box plots and histograms, retained vs churned averages, correlation heatmap, scatter explorer
Inactivity: churn by active/inactive and by days-since-purchase bucket
At-risk customers: table of high-value customers with CSV download
<!-- Add a screenshot: ![Dashboard](images/dashboard.png) -->
🗂️ Dataset

customers.csv: one row per customer.

Column	Description
age	Customer age
country	Customer country
registration_date	Date the customer signed up
total_orders	Number of orders placed
total_spend_usd	Total spend in USD
days_since_last_purchase	Days since last order
reviews_given	Number of reviews written
avg_review_score	Average review rating
returns_made	Number of returns
churned	1 = churned, 0 = retained
🛠️ Tech Stack

Python · Pandas · NumPy · Matplotlib · Seaborn · Plotly · Streamlit

🚀 Getting Started
bash
# 1. Clone the repository
git clone https://github.com/<your-username>/customer-churn-analysis.git
cd customer-churn-analysis

# 2. (Optional) create a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the dashboard
python -m streamlit run churn_dashboard.py

If customers.csv is not found, upload it from the dashboard sidebar.

📁 Project Structure
customer-churn-analysis/
├── churn_dashboard.py    # Streamlit dashboard
├── churn_analysis.py     # EDA script (pandas, seaborn, matplotlib)
├── customers.csv         # Dataset
├── requirements.txt
└── README.md
🔭 Next Steps
Build a churn prediction model (e.g. logistic regression, random forest)
Add feature importance to see which behaviours drive churn most
Add customer segmentation (RFM analysis)
👤 Author

[Your Name] LinkedIn · GitHub
