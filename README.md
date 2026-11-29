> 📊 **free trading signals — daily picks** · [daily picks](https://194-242-56-10.sslip.io/m/gh)

# UPI Market Analysis

An end-to-end data analytics project covering India's UPI payments market, built from public NPCI data (Jan 2024 to Sep 2026): a data pipeline, a Power BI dashboard, and an investor brief.

### **The question:** where is UPI growth coming from, is the market concentrated in a few apps, and is growth slowing?

**Who it's for:** investors and analysts following India's digital payments sector. The full findings, charts and caveats are in the report, which is the best place to start.

**Read the report:** [`UPI_Investor_Report.pdf`](UPI_Investor_Report.pdf)

![Market overview](docs/dashboard_page1.png)
![Concentration](docs/dashboard_page2.png)
![Challengers](docs/dashboard_page3.png)


## What's in this repository

| File | What it is |
|---|---|
| `upi_pipeline.py` | Python pipeline: reads the monthly NPCI files, cleans them, loads a SQLite star schema, validates against NPCI totals, and exports CSVs for Power BI |
| `ticket_decomposition.py` | Splits the fall in average payment size into within-app and mix effects |
| `UPI_Dashboard.pbix` | Three-page Power BI dashboard (needs Power BI Desktop, Windows) |
| `UPI_Investor_Report.pdf` | Six-page investor brief |
| `out/cleaning_log.md` | Every cleaning decision and validation result |

The raw NPCI data and the generated database are not committed (see `.gitignore`).

## My process

1. **Data collection.** I downloaded the monthly app-wise statistics, the retail payments PDF and product statistics from NPCI's website. Six months wasn't enough to show a trend, so I went back to Jan 2024 (33 months). October 2026 isn't published yet.
2. **Built the pipeline with Claude.** Claude wrote the code that reads the monthly files, cleans them, loads a SQLite database and checks the totals against NPCI's. I ran it and audited the cleaning log.
3. **Tested the ticket-size findings.** *Ticket size* is the average value of one payment (total rupees divided by number of transactions). It fell about 19% since Jan 2024, so I ran a decomposition to see whether payments are shrinking inside existing apps or shifting between apps.
4. **Built the dashboard.** Three Power BI pages (market overview, concentration, challengers) on top of the exported tables, with the headline numbers checked against the database.
5. **Chose the client type and wrote up the findings.** I picked investors as the audience and wrote the results up as a six-page brief (drafted with Claude, see below).

## Where I used AI

**Claude (Anthropic)** helped with:
- scoping the project and the analysis plan
- the pipeline code and the ticket-size decomposition method
- step-by-step guidance and DAX for the Power BI build
- drafting the report text and charts from the pipeline's database

**ChatGPT** was used for debugging and for understanding tool complexity.

The data collection, running and reviewing the pipeline, the SQL checks, the Power BI build and validation, and the choice of audience and framing were mine.

## How to run

```bash
pip install openpyxl
python upi_pipeline.py --raw "UPI data" --product "Product-Statistics-UPI-Product-statistics-upi-2026-27-Monthly.xlsx" --out out
python ticket_decomposition.py --db out/upi.db
```

Download the monthly files from NPCI's website and put them in `UPI data/`, one `.xlsx` per month, with `YYYY-Mon` in the filename (for example `...-2026-Sep.xlsx`). To add a new month, drop its file in and rerun the first command.

## Data
All data is public and published by NPCI: UPI app-wise monthly statistics, the Retail Payments Statistics PDF, and UPI product statistics. Not investment advice.

## Author

Sahil Sharma


---

### 📡 Daily signals

- free trading signals — daily picks → https://194-242-56-10.sslip.io/m/gh
- [Get the picks →](https://194-242-56-10.sslip.io/m/gh)
