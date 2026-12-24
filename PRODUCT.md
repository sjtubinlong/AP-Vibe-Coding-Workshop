# Iowa Sample Sales Dashboard

## Users and decisions

Sales analysts and business stakeholders use the dashboard to review monthly
sales and estimated gross margin for the Iowa sample. They use these results to
identify changes over time and decide which months or product categories need
further investigation.

## Input data

The dashboard uses records with these fields:

The fixed sample is sourced from `bigquery-public-data.iowa_liquor_sales.sales`
and has one record per date and category.

| Field | Description |
| --- | --- |
| `date` | Date associated with the sales record |
| `category` | Product category |
| `sales` | Sales amount |
| `cost` | Cost amount used in the estimated gross margin calculation |

## Dashboard

- Show monthly sales and estimated gross margin in a Summary and chart.
- Default the date filter to January 1 through December 31, 2025.
- Let users filter by date and category. Update the Summary and chart to
  reflect the current filters.
- Use English for the interface, explanatory text, fields, and charts.

## Export

Allow users to download the current Summary as a CSV. Its monthly rows and
values must match the Summary displayed with the current date and category
filters. Use English column names and labels in the export.

## Definitions and limitations

- Estimated gross margin = (total sales - total cost) / total sales. When
  total sales is zero, display —. Do not average row-level gross margins.
- The fixed sample cannot represent statewide trends.
- With the same filters, the dashboard and CSV results must match.

## 2025 acceptance values

For the full 2025 sample, expect 282 records, sales of 42,770.43, cost of
28,516.73, gross profit of 14,253.70, and gross margin of 33.33%.

## Out of scope

Forecasting and deployment are not part of this work.

## Monthly chart selection

- Clicking a monthly bar selects the intersection of that month and the
  currently applied date range, retaining the selected category.
- The Summary, automatic summary, and CSV download must follow the resulting
  filters. Reset restores the full 2025 date range.
- For the fixed sample, April 2025 with all categories has 34 records and
  sales of 6,108.99.
