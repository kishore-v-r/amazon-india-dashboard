"""Amazon India Dashboard — Sapphire IQ AI/ML Internship Project 1
Analysis script: cleans data, computes KPIs/insights, saves charts + summary JSON.
Run: python analysis.py
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).parent
plt.rcParams.update({"figure.dpi": 140, "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold"})
NAVY, ORANGE, TEAL, GOLD = "#131921", "#FF9900", "#146EB4", "#F5C542"

def load_clean():
    df = pd.read_excel(BASE / "data" / "Amazon Sales Data India.xlsx")
    df.to_csv(BASE / "data" / "amazon_sales_raw.csv", index=False)
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
    df = df.dropna(subset=["Order_Date"]).drop_duplicates(subset=["Order_ID"])
    for c in ["Category","Product","Payment_Method","Fulfillment","Order_Status","Ship_State"]:
        df[c] = df[c].astype(str).str.strip()
    df["YearMonth"] = df["Order_Date"].dt.to_period("M").astype(str)
    df["Profit_Margin_Pct"] = np.where(df.Total_Sales_INR>0, df.Profit_INR/df.Total_Sales_INR*100, 0)
    df.to_csv(BASE / "data" / "amazon_sales_cleaned.csv", index=False)
    return df

def inr(x): return f"₹{x/1e7:.2f} Cr" if abs(x)>=1e7 else f"₹{x/1e5:.1f} L"

def main():
    df = load_clean()
    delivered = df[df.Order_Status=="Delivered"]
    k = {
        "rows": int(len(df)), "date_min": str(df.Order_Date.min().date()), "date_max": str(df.Order_Date.max().date()),
        "total_sales": float(df.Total_Sales_INR.sum()), "total_profit": float(df.Profit_INR.sum()),
        "total_orders": int(df.Order_ID.nunique()), "units": int(df.Quantity.sum()),
        "aov": float(df.Total_Sales_INR.mean()), "margin_pct": float(df.Profit_INR.sum()/df.Total_Sales_INR.sum()*100),
        "delivered": int((df.Order_Status=="Delivered").sum()), "shipped": int((df.Order_Status=="Shipped").sum()),
        "returned": int((df.Order_Status=="Returned").sum()), "cancelled": int((df.Order_Status=="Cancelled").sum()),
    }
    k["return_rate"] = k["returned"]/k["rows"]*100; k["cancel_rate"] = k["cancelled"]/k["rows"]*100
    k["lost_revenue"] = float(df[df.Order_Status.isin(["Returned","Cancelled"])].Total_Sales_INR.sum())

    monthly = df.groupby("YearMonth").agg(sales=("Total_Sales_INR","sum"), profit=("Profit_INR","sum"), orders=("Order_ID","count")).reset_index()
    cat = df.groupby("Category").agg(sales=("Total_Sales_INR","sum"), profit=("Profit_INR","sum"), units=("Quantity","sum"), orders=("Order_ID","count")).sort_values("sales", ascending=False)
    cat["margin"] = cat.profit/cat.sales*100
    top_prod = df.groupby("Product").agg(sales=("Total_Sales_INR","sum"), profit=("Profit_INR","sum"), units=("Quantity","sum")).sort_values("sales", ascending=False).head(10)
    state = df.groupby("Ship_State").agg(sales=("Total_Sales_INR","sum"), profit=("Profit_INR","sum"), orders=("Order_ID","count")).sort_values("sales", ascending=False)
    pay = df.groupby("Payment_Method").agg(sales=("Total_Sales_INR","sum"), profit=("Profit_INR","sum"), orders=("Order_ID","count")).sort_values("sales", ascending=False)
    ful = df.groupby("Fulfillment").agg(sales=("Total_Sales_INR","sum"), profit=("Profit_INR","sum"), orders=("Order_ID","count")).sort_values("sales", ascending=False)
    status = df.Order_Status.value_counts()
    cat_loss = df[df.Order_Status.isin(["Returned","Cancelled"])].groupby(["Category","Order_Status"]).size().unstack(fill_value=0)
    disc = df.groupby("Discount_Pct").agg(orders=("Order_ID","count"), margin=("Profit_Margin_Pct","mean"), sales=("Total_Sales_INR","sum"))

    insights = {
        "kpis": k,
        "top_category": {"name": cat.index[0], "sales": float(cat.sales.iloc[0]), "share_pct": float(cat.sales.iloc[0]/k["total_sales"]*100), "margin": float(cat.margin.iloc[0])},
        "best_margin_category": {"name": cat.margin.idxmax(), "margin": float(cat.margin.max())},
        "top_product": {"name": top_prod.index[0], "sales": float(top_prod.sales.iloc[0])},
        "top_state": {"name": state.index[0], "sales": float(state.sales.iloc[0]), "orders": int(state.orders.iloc[0])},
        "top_payment": {"name": pay.index[0], "share_pct": float(pay.sales.iloc[0]/k["total_sales"]*100)},
        "top_fulfillment": {"name": ful.index[0], "share_pct": float(ful.sales.iloc[0]/k["total_sales"]*100)},
        "best_month": {"month": monthly.loc[monthly.sales.idxmax(),"YearMonth"], "sales": float(monthly.sales.max())},
        "worst_month": {"month": monthly.loc[monthly.sales.idxmin(),"YearMonth"], "sales": float(monthly.sales.min())},
    }
    (BASE/"reports"/"insights.json").write_text(json.dumps(insights, indent=2))
    for name, frame in [("monthly",monthly),("category",cat),("top_products",top_prod),("state",state),("payment",pay),("fulfillment",ful)]:
        frame.to_csv(BASE/"reports"/f"{name}.csv")

    # Charts
    img = BASE/"images"
    fig, ax = plt.subplots(figsize=(10,4.2))
    ax.plot(monthly.YearMonth, monthly.sales/1e5, marker="o", color=ORANGE, label="Sales (₹ lakh)")
    ax.plot(monthly.YearMonth, monthly.profit/1e5, marker="s", color=TEAL, label="Profit (₹ lakh)")
    ax.set_title("Monthly Sales & Profit Trend"); ax.legend(); plt.xticks(rotation=45, ha="right"); plt.tight_layout(); plt.savefig(img/"monthly_trend.png"); plt.close()

    fig, ax = plt.subplots(figsize=(9,4.5))
    cat.sales.div(1e5).plot.barh(ax=ax, color=TEAL); ax.set_xlabel("Sales (₹ lakh)"); ax.set_title("Sales by Category"); plt.tight_layout(); plt.savefig(img/"category_sales.png"); plt.close()

    fig, ax = plt.subplots(figsize=(9,4.8))
    top_prod.sales.div(1e5).iloc[::-1].plot.barh(ax=ax, color=ORANGE); ax.set_xlabel("Sales (₹ lakh)"); ax.set_title("Top 10 Products by Sales"); plt.tight_layout(); plt.savefig(img/"top_products.png"); plt.close()

    fig, axes = plt.subplots(1,2,figsize=(10,4.2))
    status.plot.pie(ax=axes[0], autopct="%1.1f%%", colors=[TEAL,ORANGE,"#D9534F",GOLD]); axes[0].set_ylabel(""); axes[0].set_title("Order Status")
    pay.sales.div(1e5).plot.bar(ax=axes[1], color=NAVY); axes[1].set_ylabel("Sales (₹ lakh)"); axes[1].set_title("Sales by Payment Method"); axes[1].tick_params(axis="x", rotation=30)
    plt.tight_layout(); plt.savefig(img/"status_payment.png"); plt.close()

    fig, ax = plt.subplots(figsize=(9,4.8))
    state.sales.head(12).div(1e5).iloc[::-1].plot.barh(ax=ax, color=TEAL); ax.set_xlabel("Sales (₹ lakh)"); ax.set_title("Top 12 States by Sales"); plt.tight_layout(); plt.savefig(img/"state_sales.png"); plt.close()

    fig, axes = plt.subplots(1,2,figsize=(10,4.2))
    ful.sales.div(1e5).plot.bar(ax=axes[0], color=ORANGE); axes[0].set_title("Sales by Fulfillment"); axes[0].set_ylabel("₹ lakh"); axes[0].tick_params(axis="x", rotation=20)
    if not cat_loss.empty:
        cat_loss.plot.bar(stacked=True, ax=axes[1], color=["#D9534F",GOLD]); axes[1].set_title("Returns & Cancellations by Category"); axes[1].tick_params(axis="x", rotation=35)
    plt.tight_layout(); plt.savefig(img/"fulfillment_loss.png"); plt.close()

    print(json.dumps(insights, indent=2))
    print("\nCategory:\n", cat.round(1).to_string())
    print("\nPayment:\n", pay.round(1).to_string())
    print("\nFulfillment:\n", ful.round(1).to_string())
    print("\nStatus:\n", status.to_string())
    return df, insights

if __name__ == "__main__":
    main()
