# Retail Media Uplift in Excel

Do in-store displays and mailers really sell more soft drinks, or is it just the price cut?

![Dashboard](images/dashboard.PNG)

## What I found

- Drinks with both a display and a mailer sold **420% more** per row than drinks with no media.
- Price cuts often ran in the same weeks. When I compared weeks with a similar price cut, the uplift was **61% to 320%**.
- The gap was biggest when the price cut was 30% or more.
- A display or a mailer on its own did not win at every price level. Using both together did.

One row is one product, in one store, in one week.

| Price cut | No media | Display and mailer | Uplift |
|---|---|---|---|
| Under 10% | 0.209 | 0.337 | 61% |
| 10% to 30% | 0.258 | 0.521 | 102% |
| 30% or more | 0.322 | 1.352 | 320% |

*Average units sold per row.*

## What is in the workbook

| Sheet | What it does |
|---|---|
| Dashboard | Key numbers, three charts and a pack type filter |
| Analysis | Uplift tables built with formulas |
| Pivot | PivotTables behind the charts, also used to check the formulas |
| Break-even | The most you could spend on media before losing money |
| Data | 47,788 rows of sales, media and price data |
| Products, Codes | Lookup tables |

**Excel skills used:** Tables, IF, VLOOKUP, COUNTIFS, SUMIFS, AVERAGEIFS, INDEX and MATCH, PivotTables, PivotCharts, slicers and data validation.

## Data

The data comes from [The Complete Journey](https://github.com/bradleyboehmke/completejourney) by 84.51°, shared under a CC0 licence. It is real US supermarket data from 2017.

I used 25 best-selling soft drinks in 40 stores over 52 weeks. Weeks with no sales are kept, so the averages are fair. `prepare_data.py` builds the dataset from the source files.

## Limits

- This shows a link, not proof. Stores and products also differ, and media was not placed at random.
- The price cut is a weekly average across all stores, not the exact price in each store.
- The sales cover about 2,469 households, not every shopper.
- The data has no media costs, so I do not report return on ad spend. The break-even sheet uses an assumed 25% profit margin.

## How to use it

Download `retail-media-uplift.xlsx` and open it in Excel. Use the pack type filter on the Dashboard, or change the yellow cells on the Break-even sheet.

## Author

Huzaifa Aslam, MSc Data Science, University of Chester
