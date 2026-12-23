# 🛒 Amazon India Dashboard

Sapphire IQ AI/ML Internship — **Project 1**, by **Kishore V R** (AI & Data Science, Velammal Engineering College).

Interactive management dashboard analysing **10,000 Amazon India orders** (2024-01-01 – 2026-08-30): sales, profit, products, order status, payment methods, fulfillment and state-wise performance.

## Key results
- Total Sales **₹15.58 crore** | Total Profit **₹3.32 crore** | Margin **21.3%**
- Orders **10,000** | Units **24,926** | AOV **₹15,579**
- Electronics & Mobiles = **79.3%** of sales; top product **Laptop Backpack**
- UPI = **50.4%** of sales; Amazon FBA = **69.0%**
- Top state **Maharashtra** (₹2.96 crore)
- Returns 4.9% + cancellations 5.0% → ₹1.56 crore revenue at risk

## Files
- `dashboard.html` — interactive dashboard (open in browser; Category/State/Status filters)
- `Amazon_India_Dashboard_Analysis.ipynb` — documented analysis notebook
- `analysis.py` — cleaning + KPI + chart pipeline
- `reports/Amazon_India_Dashboard_Report.pdf` — insights report
- `data/` — raw Excel/CSV + cleaned CSV
- `demo-video.mp4` — 2–3 min demo

## Run
```bash
pip install -r requirements.txt
python analysis.py
python build_dashboard.py
```
