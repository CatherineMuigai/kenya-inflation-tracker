# CPI data and method

## Sources and coverage

- The index values from November 2024 through November 2025 come from Figure 1 of the [November 2025 KNBS release](https://www.knbs.or.ke/wp-content/uploads/2025/11/Kenya-Consumer-Price-Indices-and-Inflation-Rates-November-2025.pdf), which also gives the monthly and annual rates for November 2025.
- The November 2026 release supplies the December 2025 to November 2026 index values and the annual rate from November 2025 to November 2026. Figure 1 shows the index, Figure 2 shows the annual rates, and Table 1 gives the latest monthly rate. [November 2026 KNBS release](https://www.knbs.or.ke/wp-content/uploads/2026/11/Kenya-Consumer-Price-Indices-and-Inflation-Rates-November-2026.pdf)
- For February, September and October 2026, the CSV links to that month's release for the published monthly rate. [February](https://www.knbs.or.ke/wp-content/uploads/2026/02/Kenya-Consumer-Price-Indices-and-Inflation-Rates-February-2026.pdf) · [September](https://repository.knbs.or.ke/entities/publication/a35679f7-4a46-4f87-997e-f431def2e297) · [October](https://repository.knbs.or.ke/entities/publication/1b0f4cfb-4f47-461e-8f8d-5d6161993b60)

The dataset has one national index observation per month. Blank official rates were not transcribed. The results preserve those blanks and calculate a comparison wherever the reference month is available. This educational case reproduces selected numeric facts with attribution and links to the source reports. KNBS identifies the October repository item as CC BY-NC 4.0. The source reports and their terms remain with KNBS.

## Calculation

Subtract 1 from the current index divided by the comparison index and multiply by 100. Use the previous calendar month for the monthly rate and the same month in the previous year for the annual rate. The index is on the February 2019 = 100 base. A change from 7.3% to 7.6% equals 0.3 **percentage points**. CPI is a national estimate across a weighted basket, so its trend can differ from the price changes a particular household experiences.

The code uses decimal arithmetic. When a result calculated from the displayed CPI values differs from the one-decimal official rate, it tests the smallest and largest ratios compatible with the displayed inputs. The extremes pair the low numerator with the high denominator and vice versa, allowing 0.005 index points in either direction. If that range overlaps the rounding interval for the official rate, the difference is plausibly due to precision. The comparison cannot recover the unpublished values. If the intervals do not overlap, the script flags the source row for investigation and stops the brief from being regenerated.

This version tracks the national headline. The KNBS report separately provides spending divisions, which have different weights. See the source tables when making claims about a specific division.
