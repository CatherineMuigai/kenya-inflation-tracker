# Kenya inflation tracker

What changed in the national Consumer Price Index (CPI), and can a reader reproduce the headline? This project checks published changes against the displayed index, produces a monthly brief, and lets you explore earlier reporting months.

**[Read the November 2026 brief](reports/latest.md)** · **[See the source and method notes](docs/methodology.md)**

In November 2026 the national CPI was **158.30**, with **0.4% month-on-month** and **7.6% year-on-year** inflation. Annual inflation was up **0.3 percentage points** from October. Those rates tell you how the index changed over different comparison periods. [November 2026 KNBS release](https://www.knbs.or.ke/wp-content/uploads/2026/11/Kenya-Consumer-Price-Indices-and-Inflation-Rates-November-2026.pdf)

## Run it

From this folder, Python 3.10 or newer can run the brief and tests offline. They use only Python's standard library. On Windows, use `py` instead of `python` if that's how you start Python.

```powershell
python cpi_tracker.py --check
python cpi_tracker.py
python -m unittest discover -s tests -v
```

To explore the series with the month selector, install the optional app dependency once while online, then run the app locally:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

## Try the rounding check

Pick February 2026 in the app, or find it in the [brief](reports/latest.md). Dividing **149.20** by **143.12** and subtracting 1 gives approximately **4.248%**, which rounds to **4.2%**. KNBS reports **4.3%**. Both printed index values are rounded to two decimals. If you allow for that rounding, the possible result spans the 4.25% cutoff. The tracker labels the difference **rounding-compatible** and keeps the published rate on screen.

To add a month, transcribe one row from the new official release into a copy of [the CSV](data/kenya_cpi.csv), including its source link. Run `python cpi_tracker.py --input path/to/copy.csv --check`. The script rejects missing or duplicate months and flags a disagreement that can't be explained by rounding. Check it before generating a new brief.
