# Pharmaceutical marketing effectiveness and sales force optimization

**Florida Medicare Part D · Jardiance and Farxiga · 2021–2023**  
Independent portfolio case by Tejdeep Reddy Gudise. No manufacturer or consulting firm commissioned this study.

**Decision** — Should the field team shift visits toward high-volume practices where Jardiance has a smaller share?

**Recommendation** — Test the idea in a controlled pilot. Jardiance grew rapidly, yet Farxiga grew faster. A group of 432 prescribers warrants investigation, but the public data cannot tell us whether an additional visit would change prescribing. Historical payment records contributed little to forecast accuracy. Keep the field budget unchanged until a pilot measures the value of changing coverage.

## Project Structure

```text
pharma-commercial-analytics/
│
├── data/
│   └── panel.csv.gz           # Processed prescriber-year dataset
│
├── docs/
│   ├── METHODS.md             # Statistical methodology and assumptions
│   ├── cms.sha256             # CMS data integrity checksums
│   └── partd.sha256           # Medicare Part D checksums
│
├── results/
│   ├── market.csv             # Market share and prescription trends
│   ├── segment.csv            # Prescriber segmentation
│   ├── spec.csv               # Specialty-level analysis
│   ├── models.csv             # Regression estimates
│   ├── welch.csv              # Hypothesis testing results
│   ├── validation.csv         # Cross-validation metrics
│   ├── retention.csv          # Cohort retention analysis
│   ├── registry.csv           # NPI registry matching results
│   ├── allocation.csv         # Optimized resource allocation
│   └── scenarios.csv          # Sensitivity and scenario analysis
│
├── acquire.py                 # Prescription and registry data acquisition
├── payments.py                # CMS Open Payments data acquisition
├── cohort.sql                 # SQL filtering and cohort construction
├── registry.py                # Provider registry validation
├── link.py                    # Dataset integration and preprocessing
├── analyze.py                 # Statistical analysis and regression modelling
├── optimize.py                # Constrained sales force optimization
├── verify.py                  # Independent regression verification
├── tests.py                   # Data quality and consistency checks
├── dashboard.py               # Interactive dashboard generation
├── tableau.py                 # Tableau workbook generation
│
├── Explore.html               # Interactive analytics dashboard
├── Florida.twbx               # Tableau packaged workbook
├── Capacity.xlsx              # Excel resource allocation scenario model
├── Executive.pptx             # Executive presentation and recommendations
│
├── requirements.txt           # Python dependencies
├── run.sh                     # End-to-end execution script
├── .gitignore                 # Git exclusion rules
└── README.md                  # Project overview and documentation
```

Start with [the six-slide briefing](Executive.pptx), download and open [the interactive dashboard](Explore.html) locally, or inspect [the statistical methods](docs/METHODS.md). The repository includes a [capacity calculator](Capacity.xlsx) and [Tableau workbook](Florida.twbx).

## 1. Growth masked a loss of competitive share

| Year | Observed prescribers | Jardiance 30-day fills | Farxiga 30-day fills | Jardiance share |
|---|---:|---:|---:|---:|
| 2021 | 5,918 | 343,072 | 117,075 | 74.56% |
| 2022 | 8,643 | 536,329 | 257,645 | 67.55% |
| 2023 | 11,738 | 800,809 | 490,773 | 62.00% |

[Market calculations](results/market.csv) use the sum of published Jardiance fills divided by the sum for both brands. These are **two-brand shares of reported Medicare fills**. They exclude other therapies, payers and suppressed records. Fills in the table are rounded. The panel contains 26,299 prescriber-years across 13,496 unique NPIs, including non-physician clinicians.

Could new prescribers alone explain the decline? Among the same 1,121 NPIs reporting both brands in all three years, the aggregate share also fell, from 65.08% to 57.42%. That check removes changes in cohort membership, although volume weights within that group can still shift.

CMS suppresses low claim counts. Even allowing up to ten claims for each missing brand among visible NPIs, the **claims** share intervals for 2021 (64.51–74.27%) and 2023 (56.55–61.76%) do not overlap. This check concerns claims only. See the [assumptions](docs/METHODS.md).

## 2. Investigate a specific group before changing coverage

Of 11,738 prescribers observed in 2023, 4,763 had published records for both brands. Segment only those with both visible, so a suppressed cell does not become an apparent zero. The top quartile threshold was 230.6 combined standardized fills, including ties. The 50% split represents parity between two brands.

| 2023 dual reporters | NPIs | Combined fills | Jardiance share |
|---|---:|---:|---:|
| Top quartile, below parity | 432 | 179,123 | 30.91% |
| Top quartile, at or above parity | 760 | 326,997 | 71.43% |
| Other, below parity | 1,320 | 152,529 | 35.69% |
| Other, at or above parity | 2,251 | 262,091 | 67.12% |

The first group accounted for **19.45% of dual-reporter fills** with 9.07% of dual reporters. This defines a research priority, not a pool of prescriptions available for conversion. [Segment evidence](results/segment.csv)

Start by investigating specialty and access. Among dual reporters, Jardiance represented 25.4% of nephrology fills (161 NPIs) and 66.8% of endocrinology fills (286 NPIs). Ask whether patient mix, coverage and clinical indications explain the gap before recommending education. [Specialty evidence](results/spec.csv)

## 3. What did reported payments tell us?

Of 2,851 dual reporters in 2022, 1,393 had a food and beverage record mentioning Jardiance. Their mean two-brand baseline volume was 205.3 fills versus 149.2 for the comparison group. Their probability of appearing with both products in 2023 also differed (87.1% versus 79.6%). These imbalances make a simple causal comparison unreliable. [Retention audit](results/retention.csv)

The remaining 2,374 prescribers support two distinct questions.

| Question | Estimate | Interpretation |
|---|---|---|
| Did average share change differ? | +0.37 percentage points, Welch p = 0.484 | Both groups declined. The raw difference is inconclusive. |
| Conditional on baseline share, volume, specialty and competitor exposure, did next-year share differ? | +1.62 points, HC3 95% CI 0.43 to 2.82, p = 0.0076 | Positive adjusted association. Unmeasured selection remains plausible. |
| Does restricting to single-product records change the result? | +1.70 points, 95% CI 0.60 to 2.81 | The direction persists under a stricter exposure definition. |

[Welch test](results/welch.csv) · [Regression estimates](results/models.csv) · [Five-fold validation](results/validation.csv)

The adjusted model estimates a conditional difference in share levels. The raw test compares changes without adjustment. The contrast matters because the groups began at different levels. Neither estimates a sales-call effect.

**Prediction check.** Carrying forward 2022 share produced a mean absolute error of 9.962 percentage points. Adding baseline characteristics reduced that to 9.471. Including both brands’ payment indicators lowered it to 9.457. A 0.014-point improvement offers little justification for using payment history to prioritize visits. The folds hold out people within the same year transition. Future-year performance remains unknown.

## 4. How fragile is the proposed allocation?

**Simulation only.** The data contain no representative visit history. Allocate 9,526 hypothetical calls among 4,763 dual reporters, with at most four each. Equal coverage gives two calls each. The volume plan weights by total fills. The headroom plan weights by Farxiga fills as an intentionally testable assumption.

| Assumed response | Equal | Volume plan | Headroom plan |
|---|---:|---:|---:|
| Proportional to Farxiga fills | 100 | 112.5 | 116.2 |
| Faster saturation | 100 | 100.9 | 102.5 |
| Proportional to total fills | 100 | 113.3 | 108.0 |
| Same for every prescriber | 100 | 87.4 | 85.8 |

Scores are hypothetical utility indices relative to equal coverage under each assumption. They are **neither prescription lift nor ROI**. The headroom plan doubles the 432-person group's calls from 864 to 1,728, reaching the four-call cap for everyone in it. Across all groups it leaves 779 prescribers without a call. The business has to weigh that reach loss against unverified returns. [Allocation](results/allocation.csv) · [Sensitivity analysis](results/scenarios.csv)

## 5. What management should do

1. Refresh the cohort with current CRM contacts, formulary access and appropriate practice-level clinical context. Exclude ineligible practices. Confirm medical and compliance review before outreach.
2. Randomize comparable practices within specialty and volume strata to normal coverage or a revised schedule with equal total resources. Avoid cross-arm spillover. Record actual visits separately from payments.
3. Before launch, estimate practice clustering and sample size from baseline variation. Specify a minimum worthwhile effect, reach floor and cost ceiling. Assess six-month change in two-brand share by assigned group with practice-clustered uncertainty using timely internal claims. Public annual files alone cannot measure this pilot.
4. Expand only if the interval clears the prespecified business threshold and safeguards hold. Otherwise retain coverage and investigate access barriers.

## Reproduce on macOS

Use Python 3.13.9 and run these commands after extracting the ZIP to Downloads (adjust the path if needed). The included pseudonymous panel allows an offline analysis after package installation. Python runs every analytical step, including the independent NumPy verification. No additional statistical software is needed.

```bash
cd ~/Downloads/pharma-commercial-analytics
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash run.sh
```

For a complete rebuild, run `bash run.sh --raw` with curl, internet access and at least 22 GB free. This downloads three Florida partitions, the December 2026 NPPES snapshot and the 2022 General Payments release. It verifies checksums and rebuilds the compact panel. CMS may retire dated URLs. The offline workflow remains available. Avoid committing raw data. See [data provenance](docs/METHODS.md).

| File | Purpose |
|---|---|
| acquire.py, payments.py | Pinned downloads and resumable payment chunks |
| cohort.sql, registry.py, link.py | DuckDB filtering, registry audit and payment linkage |
| analyze.py, verify.py | Statistics, cross-validation and independent HC3 replication |
| optimize.py, tests.py | Equal-cost integer allocation and consistency checks |
| dashboard.py, tableau.py | Rebuild local interactive and Tableau files |

The Tableau package is an XML-validated draft. It has not been opened in Tableau Desktop. If prompted, reconnect the text source to results/market.csv. Its two worksheets compare annual volumes across overlapping cohorts. Explore.html also includes specialty ranking and scenario controls. The Excel blue cells accept positive budget, cost, rep and capacity inputs. It scales the existing group mix and rounds down. Individual optimization runs separately in Python.

## Scope and reuse

This is a historical, observational case study using a third-party Part D mirror and official CMS payment and registry files. No endorsement by CMS, ZS or a manufacturer is implied. Check upstream terms before redistributing source data. Use aggregate findings for portfolio discussion. Do not treat the panel as a contact list.
