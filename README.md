# BlissBaby Amazon Advertising Profitability Analysis

Sponsored Products profitability analysis for 7 BlissBaby SKUs on Amazon US, October to November 2025. Built with SQL, Python and Power BI.

## Key Findings

**Advertising is running above break-even on every SKU, and it turns a profitable catalog into a loss.**

| Metric | Value |
|---|---|
| Total sales | $27,299.49 |
| Profit before advertising | $8,477.57 (31.1% of sales) |
| Sponsored Products spend | $9,359.90 |
| Net profit | **-$882.33 (-3.23% margin)** |
| ACoS (actual) | **68.67%** |
| Break-even ACoS | **31.05%** |
| TACoS | 34.29% |

Break-even ACoS is the share of each ad-attributed sale that can go to ads before that sale stops making money:

```
Break-even ACoS = (Sales - COGS - Referral fees - FBA fees) / Sales
```

At 68.67%, the account spends about $2.21 on ads for every $1 of margin those ad sales generate. Ad spend ($9.36K) is larger than the entire pre-ad profit ($8.48K).

### Where the loss comes from

| SKU | Product | Sales | Ad spend | Net profit | ACoS | Break-even ACoS | ROAS | Ad share of sales |
|---|---|---|---|---|---|---|---|---|
| UB0101 | Baby Oil | $8,434 | $3,840 | **-$1,350** | 76.6% | 29.5% | 1.31 | 59% |
| USP103 | Sunscreen Stick SPF 50 | $3,495 | $1,700 | **-$621** | 61.9% | 30.9% | 1.62 | 79% |
| USP101 | Sunscreen SPF 30 | $808 | $349 | -$61 | 53.1% | 35.7% | 1.88 | 81% |
| USP102 | Sunscreen SPF 50 | $4,633 | $1,734 | -$18 | 60.2% | 37.0% | 1.66 | 62% |
| UBW101 | Shampoo and Body Wash | $2,557 | $759 | $80 | 100.2% | 32.8% | 1.00 | 30% |
| UBL101 | Baby Lotion | $1,915 | $212 | $380 | 56.3% | 30.9% | 1.77 | 20% |
| UDC101 | Diaper Rash Cream Spray | $5,458 | $765 | $708 | 63.8% | 27.0% | 1.57 | 22% |

- **UB0101 and USP103 account for $1,971 of losses**, more than twice the account's total net loss. Together they take 59% of ad spend.
- The four profitable SKUs are the **least ad-dependent** (20% to 30% of sales from ads). Their profit comes from organic sales, not from their campaigns, which are also above break-even.
- UBW101 has the worst ad efficiency in the account: $759 spent to return $758 in attributed sales.

## Recommendations

| Priority | Action | Reasoning |
|---|---|---|
| 1 | **Cut UB0101 bids toward a 30% target ACoS.** Pause keywords with spend and no orders, and move converting search terms to exact match. | Largest single loss (-$1,350) and 41% of all ad spend. It needs about $1,350 less spend at current sales to break even. |
| 2 | **Restructure USP103 campaigns.** Lower bids on generic sunscreen terms and keep branded terms. | -$621 with 79% of sales from ads, so the SKU depends on paid traffic. Cut gradually and watch organic rank. |
| 3 | **Pause or rebuild UBW101 ads.** | ROAS of 1.00 means ads only pay back their own cost. Organic sales (70%) carry the SKU's profit. |
| 4 | **Hold UDC101 and UBL101 spend flat; do not move freed budget to them.** | They are profitable, but their ACoS (63.8%, 56.3%) is also about double break-even. Extra spend there would lose money too. |
| 5 | **Treat USP102 as the test case for bid optimization.** | Only $18 from break-even, so a small ACoS improvement makes it profitable. |
| 6 | **Watch USP101 returns** before scaling it. | Highest return rate (6.5%), but only 3 returns on 46 units, so the sample is small. |

If all campaigns ran at their break-even ACoS on the same attributed sales, ad spend would fall from $9,360 to about $4,320. This is an upper bound, because part of the attributed sales would be lost with lower bids.

## Supporting Analysis

### Returns: the November spike is mostly a lag effect

The raw count looks like a November problem: 28 of 34 returns (82%) were processed in November. October was the bigger sales month (954 units vs 770), so the count alone is misleading. Matching each return to its original order shows:

| Order month | Units sold | Units returned | Return rate |
|---|---|---|---|
| October 2025 | 954 | 26 | 2.7% |
| November 2025 | 770 | 6 | 0.8% * |

\* November orders had less time to be returned before the data ends on November 30, so this rate is understated.

21 of the 28 November returns came from October orders. The overall return rate is 2.0% (34 of 1,724 units). Top reasons: unwanted item (9), defective (8), ordered wrong item (5).

### Organic vs ad-attributed sales

Ad-attributed sales are 50% of total sales overall, and 59% for UB0101. A high organic share for a SKU is consistent with brand recognition, but this data cannot prove it. Ads also lift organic rank, and the 7-day attribution window misses some ad-influenced purchases. **Hypothesis to test:** reduce UB0101 bids for 2 to 4 weeks and measure whether organic units hold.

## Assumptions and Limitations

- **Period:** October 1 to November 30, 2025 (2 months). The Power BI month axis shows January to December, but only October and November contain data.
- **Referral fee:** a flat 15% of item price for every SKU, hard-coded in the DAX `Total Fees` measure.
- **FBA fee and COGS:** per-unit values from the `Cross_Reference` sheet. Storage fees and royalties are excluded.
- **Ad spend:** Sponsored Products only. Sponsored Brands ($926 spend, $1,110 sales) is excluded, so true advertising cost is higher.
- **ACoS uses 7-day attributed sales** as reported by Amazon. Attributed sales can include purchases of other SKUs (halo).
- **Sales** use `item-price` for Shipped and Pending orders. Returns are not deducted from sales in the net profit figure.
- **Cleaned CSVs:** `outputs/cleaned/sponsored_products.csv` contains imputed spend values (13 rows set to 132.405), so ad spend there totals $3,717 instead of $9,360. ROAS figures in `KeyInsights.ipynb` and `detailed_analysis.py` come from that file and are higher than actual. All figures in this README come from the raw workbook and match the Power BI model. Run `analysis/profitability.py` to reproduce them.

## Dashboard

![BlissBaby Amazon Sales Performance Dashboard](PowerBIDashboard.PNG)

The top row shows account KPIs. The table breaks profit down by SKU, with net margin highlighted green or red. The bar chart shows ad spend by SKU (red marks loss-making SKUs). The line chart shows monthly sales, net profit and TACoS. The source file is `BlissBaby_Amazon_Ads_Profitability.pbix` (requires Power BI Desktop).

## Data Model

Power BI star schema with one product dimension and three fact tables, joined on `AMZ SKU`:

```
                        ┌─────────────────────┐
                        │    Dim_Products     │
                        ├─────────────────────┤
                        │ AMZ SKU (PK)        │
                        │ ASIN                │
                        │ COST                │
                        │ FBA COST            │
                        │ REFERRAL FEE        │
                        └──────────┬──────────┘
                                   │ 1
           ┌───────────────────────┼───────────────────────┐
           │ *                     │ *                     │ *
┌──────────┴──────────┐ ┌──────────┴──────────┐ ┌──────────┴──────────┐
│   Product_Sales     │ │      Fact_Ads       │ │    Fact_Returns     │
├─────────────────────┤ ├─────────────────────┤ ├─────────────────────┤
│ amazon-order-id     │ │ Start Date          │ │ return-date         │
│ purchase-d          │ │ Campaign Name       │ │ order-id            │
│ sku (FK)            │ │ Advertised SKU (FK) │ │ sku (FK)            │
│ quantity            │ │ Impressions         │ │ quantity            │
│ item-price          │ │ Clicks              │ │ reason              │
│ order-status        │ │ Spend               │ │ detailed-disposition│
│                     │ │ Sales (7 day)       │ │                     │
└─────────────────────┘ └─────────────────────┘ └─────────────────────┘
```

### DAX Measures

```dax
Total Sales    = SUM('Product_Sales'[item-price])
Total Ad Sales = SUM('Fact_Ads'[Sales])
Total Ad Spend = SUM('Fact_Ads'[Spend])

Total COGS =
SUMX('Product_Sales', 'Product_Sales'[quantity] * RELATED('Dim_Products'[COST]))

Total Fees =
SUMX(
    'Product_Sales',
    ('Product_Sales'[item-price] * 0.15) +
    ('Product_Sales'[quantity] * RELATED('Dim_Products'[FBA COST]))
)

Net Profit   = [Total Sales] - [Total COGS] - [Total Fees] - [Total Ad Spend]
Net Margin % = DIVIDE([Net Profit], [Total Sales], 0)
ACOS         = DIVIDE([Total Ad Spend], [Total Ad Sales], 0)
TACOS        = DIVIDE([Total Ad Spend], [Total Sales], 0)
```

## Repository Structure

```
├── TACOS Report_BlissBaby_Review.xlsm      Raw Amazon reports (orders, ads, returns, fees, product costs)
├── BlissBaby_Amazon_Ads_Profitability.pbix Power BI dashboard
├── PowerBIDashboard.PNG                    Dashboard screenshot
├── analysis/profitability.py               Reproduces README figures from the raw workbook
├── sql/cleaning.sql                        SQLite cleaning views
├── detailed_analysis.py                    Exploratory metrics from cleaned CSVs
├── KeyInsights.ipynb                       Exploratory notebook (returns, ads, weak performers)
└── outputs/                                SQLite database, cleaned CSVs, charts
```

## Running the Analysis

```bash
pip install -r requirements.txt
python analysis/profitability.py      # SKU profitability, break-even ACoS, return lag
python detailed_analysis.py           # exploratory metrics (see cleaned CSV note above)
jupyter notebook KeyInsights.ipynb
```

## Tech Stack

SQL (SQLite), Python (pandas, Matplotlib, Seaborn), Jupyter, Power BI (DAX)
