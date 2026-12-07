# CPI data and method

## Sources and coverage

- The index values from November 2024 through November 2025 come from Figure 1 of the [November 2025 KNBS release](https://www.knbs.or.ke/wp-content/uploads/2025/11/Kenya-Consumer-Price-Indices-and-Inflation-Rates-November-2025.pdf), which also gives the monthly and annual rates for November 2025.
- Each headline row from December 2025 to November 2026 links to its own report for the index and two published rates. The November 2026 release's figures give the same span of headline index values and annual rates for a cross-check. [November 2026 KNBS release](https://www.knbs.or.ke/wp-content/uploads/2026/11/Kenya-Consumer-Price-Indices-and-Inflation-Rates-November-2026.pdf#page=4)
- Each division record links to Table 1 of its own monthly release. The project covers all 13 divisions for January to November 2026. November 2026 was the latest release checked on 7 December 2026. [KNBS release list](https://www.knbs.or.ke/cpi-and-inflation-rates/) · [Advance release calendar](https://www.knbs.or.ke/release-calendar/)

Only the aggregate numeric values used here are transcribed into the two CSVs. Full releases and their figures are linked from the project. Several KNBS archive records, including January, September and October 2026, carry CC BY-NC 4.0. Terms may vary by item. The KNBS CPI Explorer describes its site as all rights reserved, so this project relies on the linked monthly releases for its snapshot. [January archive record](https://repository.knbs.or.ke/handle/knbs-ke-repo/851) · [September archive record](https://repository.knbs.or.ke/handle/knbs-ke-repo/1659) · [October archive record](https://repository.knbs.or.ke/handle/knbs-ke-repo/1855) · [CPI Explorer](https://cpiexplorer.knbs.or.ke/explorer)

| Input | Row and fields |
| --- | --- |
| [Headline](../data/kenya_cpi.csv) | One national observation per month. Two-decimal CPI; one-decimal published monthly and annual changes, where transcribed; source URL. |
| [Division rates](../data/division_rates.csv) | One observation per month and COICOP division code. Four-decimal basket weight; one-decimal published monthly and annual changes; Table 1 URL. |

COICOP groups household spending by purpose. The app uses shorter versions of some division names so chart labels fit. The two-digit codes retain the ordering and category correspondence from Table 1.

## Calculation

Subtract 1 from the current index divided by the comparison index and multiply by 100. Use the previous calendar month for the monthly rate and the same month in the previous year for the annual rate. The index is on the February 2019 = 100 base. A change from 7.3% to 7.6% equals 0.3 **percentage points**. CPI is a national estimate across a weighted basket, so its trend can differ from the price changes a particular household experiences.

KNBS collects retail prices from sampled outlets across 50 urban data collection zones. The rebased basket uses 2015/16 household budget survey weights. Changing the base period or basket creates a break that needs its own documented comparison. [November 2026 methodology](https://www.knbs.or.ke/wp-content/uploads/2026/11/Kenya-Consumer-Price-Indices-and-Inflation-Rates-November-2026.pdf#page=3) · [CPI rebasing report](https://www.knbs.or.ke/wp-content/uploads/2023/09/Kenya-Consumer-Price-Indices-Rebasing-Report-March-2020.pdf)

## Checks and limits

- **Headline precision.** The validator uses decimal arithmetic. When the calculated rate and published one-decimal rate differ, it varies each displayed index by 0.005 and checks whether the implied rate interval overlaps the published rounding interval. February 2026 spans about **4.241%–4.255%**. The official Leading Economic Indicators table prints **4.25%** at two decimals, and the CPI release prints **4.3%** at one. Both can fit the displayed index inputs. A mismatch outside the range stops report generation. [Leading Economic Indicators, Table 1(b) and Figure 1](https://www.knbs.or.ke/wp-content/uploads/2026/11/Kenya-Leading-Economic-Indicators-September-2026.pdf#page=12)
- **Division input.** The validator checks consecutive months, unique month-and-code pairs, all 13 divisions, one Table 1 source per month, and a matching headline month. Weights must sum to 100% within **0.00065 percentage points**, allowing each of 13 displayed weights to differ by at most half its last decimal. The published weights sum to **100.0002%**.
- **Division interpretation.** Division rates are published changes retained as transcribed. Their source tables provide weights and rates. Recalculating those rates needs the underlying division index levels. Exact percentage-point contributions to headline inflation use the comparison-period index levels or a published decomposition. A basket share alone does not measure the division's contribution.
- **Missing and revised data.** Blank published rates mean they were outside the transcribed range. Rates are calculated only when their reference period is available. If KNBS revises a release, keep the earlier inputs for comparison and capture the revised link, access date and change in the next commit. This project tracks one checked input version at a time.

The command works offline. A source URL has to be on the KNBS domain and is kept for manual audit. Check it against the release before adding new data.
