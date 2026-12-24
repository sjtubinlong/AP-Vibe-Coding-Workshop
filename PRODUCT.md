# Iowa Sample Sales Dashboard

## Users and decisions

Sales analysts and business stakeholders use the dashboard to review monthly
sales and estimated gross margin for the Iowa sample. They use these results to
identify changes over time and decide which months or product categories need
further investigation.

## Input data

The dashboard uses records with these fields:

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

## Open questions

- What is the approved estimated gross margin formula and treatment of
  returns, zero sales, and missing costs?
- What records define the Iowa sample, and what are its boundaries?

## Out of scope

Forecasting and deployment are not part of this work.
