# How to defend the analysis

## Scope and provenance

The unit is a Florida prescriber observed for at least one of two exact brands in one calendar year. These are Medicare Part D dispensing claims, including refills. A standardized 30-day fill adjusts for supply duration. Neither patients, new starts nor manufacturer net revenue can be inferred. Indication, adherence and formulary access are unavailable.

* [CMS physician and drug dataset](https://data.cms.gov/provider-summary-by-type-of-service/medicare-part-d-prescribers/medicare-part-d-prescribers-by-provider-and-drug) via [mbateya's third-party Florida partitions](https://huggingface.co/datasets/mbateya/medicare_part_d_prescribers/tree/d1c9087ba195ca564be4862dd71961920c5d9295). The upstream CMS host blocked direct retrieval. The mirror has 2021–23 coverage. No claim of independent parity with CMS. Filter exact brand names and check uniqueness, specialties and minimum claims before pivoting.
* [CMS 2022 General Payments](https://openpaymentsdata.cms.gov/dataset/df01c2f8-dc1f-4e79-96cb-8208beaf143c), June 2026 release. Scan the entire US file. Match NPI irrespective of payment address, since the Part D cohort defines geography. Count distinct food and beverage records with exact, case-insensitive brand names in any of five product slots. A row can mention multiple products. Never allocate its full dollar amount to one brand. A zero means no qualifying record found. The sensitivity model requires exactly one populated product field.
* [NPPES V2](https://download.cms.gov/nppes/NPI_Files.html), December 2026. Audit NPI match, entity and practice state. A missing entity code does not imply no match. Historical geography comes from Part D. Raw download addresses and hashes are in the acquisition scripts and checksum files.

## Metric dictionary

The compact panel has a pseudonymous id, year (yr), specialty (spec), Jardiance and Farxiga fills (j, f), claims (cj, cf), food and beverage record counts (jm, fm), and single-product counts (js, fs). Payment fields outside 2022 are deliberately missing. Public records remain potentially linkable. Keep results aggregated and avoid publishing individual rankings.

CMS [suppression rules](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf) exclude cells with ten or fewer claims. The reported cohort sums available fills by brand. Both visible requires two published cells that year. Balanced dual requires both every year. The latter selects persistent prescribers and cannot represent entrants. Weighted share is sum(j)/sum(j+f) within the chosen universe. Never add these overlapping cohorts together.

Claim sensitivity assigns each absent brand 0–10 claims among observed NPIs, assuming one suppressed cell per missing brand and otherwise complete reporting. Low puts uncertainty on Farxiga, high on Jardiance. These are conditional bounds on claims, not bounds on standardized fills or the whole state. Providers missing both brands fall outside them.

## Model choices

Start with 2022 dual reporters. Compare retention before dropping those without both 2023 outcomes. A Welch test compares mean percentage-point changes across exposure groups. The primary model fits 2023 Jardiance share in points against 2022 exposure, competitor exposure, prior share, log combined fills and specialty indicators. Pool baseline specialties below 50. Each NPI contributes one observation. HC3 robust standard errors allow unequal residual variance, assuming independent providers. Practice-level dependence may narrow intervals artificially.

The prior share and payments overlap in time. Adjusting for that share may absorb part of an association. Higher-volume providers can attract more attention. Formulary, payer mix, clinical need and practice effects remain unmeasured. The coefficient describes conditional association. No credible random assignment, instrument or staggered intervention was observed. Secondary tests are exploratory.

Five deterministic folds hold out prescribers for the same 2022–23 transition. MAE and RMSE use predictions clipped to 0–100. These evaluate generalization across prescribers, not time. Compare with carrying last year's share forward and with an identical regression excluding payments. A significant exposure coefficient can coexist with negligible predictive improvement.

## Why the optimizer works

For person i and integer calls x from 0 through 4, assume utility wᵢ × (1 − exp(−k x)). Maximize the sum with exactly 9,526 calls. Parameters are illustrative. With equal call costs and no travel or territory restrictions, each successive marginal gain wᵢ × exp(−k x) × (1 − exp(−k)) decreases. Selecting the highest gains across all people necessarily includes earlier calls first. Exchanging any selected gain for an unselected one cannot improve the sum. This gives an exact solution to this restricted problem.

Design the two optimized plans with k = 0.5 and weights equal to total fills or competitor fills. Freeze both plans. Evaluate them with competitor weights at k = 0.2, 0.5, 1 and with total or uniform weights at k = 0.5. Divide each score by the equal plan score in that same world, then multiply by 100. The optimal_index column independently reoptimizes under each world. A different cost per visit or a territory constraint would require a different solver.

## Audit trail

13,496 unique Florida NPIs joined to the current registry. Of those, 13,380 had an individual entity code and 12,951 had a Florida practice state. A match measures identifier presence only. Across all 2022 cohort members there were 12,694 qualifying Jardiance mentions and 9,410 Farxiga mentions. These are overlapping record counts, not contacts. Of the 7,016 Jardiance records for 2022 dual reporters, only 3,653 had a single populated product slot. That motivates repeating the model under the stricter definition.
