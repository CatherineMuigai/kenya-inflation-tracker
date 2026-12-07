# Kenya inflation tracker

Which price changes should a team investigate when it reviews its budget? This project checks the national inflation figures against the published index, then compares the price changes and basket weights of Kenya's 13 spending divisions.

**[Monthly brief](reports/latest.md)** · **[Spending-division comparison](reports/division-watch.md)** · **[Sources and validation](docs/methodology.md)**

## What changed in November 2026

- National CPI reached **158.30**. Prices rose **0.4% from October** and **7.6% from November 2025**. The annual inflation rate was **0.3 percentage points** higher than in October. [KNBS November release](https://www.knbs.or.ke/wp-content/uploads/2026/11/Kenya-Consumer-Price-Indices-and-Inflation-Rates-November-2026.pdf)
- **Transport** had the highest annual rate at **16.9%**, down from **17.1%** in October. **Food and non-alcoholic beverages** had the largest basket weight at **32.91%**, and its annual rate climbed from **10.2% to 10.8%**. These were the only two divisions above the November headline. [October Table 1](https://www.knbs.or.ke/wp-content/uploads/2026/10/Kenya-Consumer-Price-Indices-and-Inflation-Rates-October-2026.pdf#page=5) · [November Table 1](https://www.knbs.or.ke/wp-content/uploads/2026/11/Kenya-Consumer-Price-Indices-and-Inflation-Rates-November-2026.pdf#page=5)
- The April and May releases show the size of the earlier transport jump. Division prices rose **6.5% in April** and **6.1% in May** from each prior month. The November monthly rise was **0.3%**, even though the annual rate was still elevated. [April Table 1](https://www.knbs.or.ke/wp-content/uploads/2026/04/Kenya-Consumer-Price-Indices-and-Inflation-Rates-April-2026.pdf#page=5) · [May Table 1](https://www.knbs.or.ke/wp-content/uploads/2026/05/Kenya-Consumer-Price-Indices-and-Inflation-Rates-May-2026.pdf#page=5) · [November Table 1](https://www.knbs.or.ke/wp-content/uploads/2026/11/Kenya-Consumer-Price-Indices-and-Inflation-Rates-November-2026.pdf#page=5)

For a budget review, I'd start by comparing the food purchase and transport invoices against their actual quantities and prices. The KNBS benchmark helps identify where to look. A spending decision needs the team's own cost mix and contracts.

## Run it

The offline workflow uses standard-library Python 3.10 or newer. Its inputs cover **25 headline months** and **143 spending-division observations** across January to November 2026. On Windows, use `py` if that's how you start Python.

```powershell
python cpi_tracker.py --check
python cpi_tracker.py
python -m unittest discover -s tests -v
```

For the optional dashboard, install its dependency while online. After installation it runs on the local CSVs. Select a reporting month, open **Spending divisions**, then use the comparison-period and division selectors.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

## Two checks to try

1. Select **November 2026 → Spending divisions → One month**. Information and communication shows a **−0.6%** monthly change and **+0.2%** annual change. A price level can fall during one month and still sit above its level twelve months earlier. [November Table 1](https://www.knbs.or.ke/wp-content/uploads/2026/11/Kenya-Consumer-Price-Indices-and-Inflation-Rates-November-2026.pdf#page=5)
2. Select **February 2026 → Headline and checks**. Dividing **149.20** by **143.12**, subtracting 1 and multiplying by 100 gives **4.248%**. The official annual rate is **4.3%**. Two-decimal input rounding leaves a range that crosses the 4.25% threshold, so the app keeps the official rate and flags the difference for context. [KNBS's February rate at two decimals](https://www.knbs.or.ke/wp-content/uploads/2026/04/Kenya-Leading-Economic-Indicators-February-2026.pdf#page=10)

## Update the snapshot

1. Save the new [KNBS CPI release](https://www.knbs.or.ke/cpi-and-inflation-rates/) during an online window.
2. Work from copies of [the headline input](data/kenya_cpi.csv) and [the division input](data/division_rates.csv). Append one headline row from the overview and 13 division rows from Table 1. Include each source link. Preserve leading zeros in division codes and the published decimal places.
3. Check the copies offline, using their actual paths in the command. The check validates both inputs before generating any reports.

   ```powershell
   python cpi_tracker.py --input candidate_headline.csv --divisions candidate_divisions.csv --check
   ```

4. Compare the checked values to the original release, then replace the two source CSVs with the reviewed copies and run `python cpi_tracker.py`. Review both refreshed briefs. Keep the previous input files or a Git commit so a later correction remains traceable.
