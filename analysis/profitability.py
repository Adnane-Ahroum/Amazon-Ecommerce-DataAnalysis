"""SKU-level advertising profitability, computed from the raw report workbook.

Reproduces the Power BI dashboard totals (Total Sales $27,299.49, Ad Spend
$9,359.90, ACoS 68.67%, TACoS 34.29%, Net Profit -$882.33) and adds the
break-even ACoS for each SKU.

Run from the repo root:  python analysis/profitability.py
"""
from pathlib import Path

import pandas as pd

WORKBOOK = Path(__file__).resolve().parents[1] / "TACOS Report_BlissBaby_Review.xlsm"
REFERRAL_FEE = 0.15  # assumption: flat 15% Amazon referral fee, same as the DAX model


def load():
    orders = pd.read_excel(WORKBOOK, sheet_name="Orders", usecols=range(30))
    orders = orders.dropna(subset=["amazon-order-id"])
    ads = pd.read_excel(WORKBOOK, sheet_name="Sponsored Product Advertised Pr")
    ads = ads.dropna(subset=["Advertised SKU"])
    products = (
        pd.read_excel(WORKBOOK, sheet_name="Cross_Reference")
        .drop_duplicates("AMZ SKU")
        .set_index("AMZ SKU")
    )
    returns = pd.read_excel(WORKBOOK, sheet_name="Returns")
    return orders, ads, products, returns


def sku_table(orders, ads, products, returns):
    o = orders.copy()
    o["cogs"] = o["quantity"] * o["sku"].map(products["COST"])
    o["fees"] = o["item-price"] * REFERRAL_FEE + o["quantity"] * o["sku"].map(products["FBA COST"])

    t = o.groupby("sku").agg(
        units=("quantity", "sum"),
        sales=("item-price", "sum"),
        cogs=("cogs", "sum"),
        fees=("fees", "sum"),
    )
    t = t.join(
        ads.groupby("Advertised SKU").agg(
            ad_spend=("Spend", "sum"),
            ad_sales=("7 Day Total Sales ", "sum"),
        )
    )
    t["units_returned"] = returns.groupby("sku")["quantity"].sum()
    t = t.fillna(0)

    t["contribution"] = t["sales"] - t["cogs"] - t["fees"]  # profit before ads
    t["net_profit"] = t["contribution"] - t["ad_spend"]
    t["acos"] = t["ad_spend"] / t["ad_sales"]
    t["tacos"] = t["ad_spend"] / t["sales"]
    t["roas"] = t["ad_sales"] / t["ad_spend"]
    t["break_even_acos"] = t["contribution"] / t["sales"]
    t["ad_sales_share"] = t["ad_sales"] / t["sales"]
    t["net_margin"] = t["net_profit"] / t["sales"]
    t["return_rate"] = t["units_returned"] / t["units"]
    return t.sort_values("net_profit")


def returns_by_order_month(orders, returns):
    m = returns.merge(
        orders[["amazon-order-id", "purchase-d"]],
        left_on="order-id", right_on="amazon-order-id", how="left",
    )
    m["order_month"] = pd.to_datetime(m["purchase-d"]).dt.strftime("%Y-%m")
    m["return_month"] = pd.to_datetime(m["return-dat"]).dt.strftime("%Y-%m")
    return pd.crosstab(m["order_month"].fillna("unmatched"), m["return_month"],
                       values=m["quantity"], aggfunc="sum").fillna(0).astype(int)


if __name__ == "__main__":
    orders, ads, products, returns = load()
    t = sku_table(orders, ads, products, returns)
    tot = t[["sales", "contribution", "ad_spend", "ad_sales", "net_profit"]].sum()

    pd.set_option("display.width", 200)
    pct = ["acos", "tacos", "break_even_acos", "ad_sales_share", "net_margin", "return_rate"]
    view = t.copy()
    view[pct] = (view[pct] * 100).round(1)
    print(view[["sales", "ad_spend", "net_profit", "acos", "break_even_acos",
                "roas", "tacos", "ad_sales_share", "return_rate"]].round(2).to_string())

    print("\nTotals")
    print(f"  Sales            ${tot.sales:,.2f}")
    print(f"  Ad spend         ${tot.ad_spend:,.2f}")
    print(f"  Net profit       ${tot.net_profit:,.2f}  ({tot.net_profit / tot.sales:.2%})")
    print(f"  ACoS             {tot.ad_spend / tot.ad_sales:.2%}")
    print(f"  TACoS            {tot.ad_spend / tot.sales:.2%}")
    print(f"  Break-even ACoS  {tot.contribution / tot.sales:.2%}")

    print("\nReturns: order month (rows) vs return month (columns)")
    print(returns_by_order_month(orders, returns))
