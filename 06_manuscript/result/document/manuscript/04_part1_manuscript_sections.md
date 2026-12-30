# Literature evidence prioritizes food-derived antioxidants for aqueous testing

## Abstract

Food-derived antioxidants are often compared across assays with different reaction conditions and reporting scales. We developed a workflow that links chemical identity and original measurements to conditional rank estimates for prospective aqueous testing. Automated screening assessed 76,383 provisional literature records and generated an ORAC-focused review queue. A conditional fluorescein-based oxygen radical absorbance capacity model combined 125 observations from 14 DOI reports covering 51 compounds. On 81 matched observations scored under whole-DOI holdout, the expanded model had a log-capacity root mean squared error of 0.518, compared with 0.595 for the prior model. Twelve compounds remained within ten positions of their reference rank across model scenarios and conservative source-deletion bounds. The resulting set provides candidates for experimental qualification and shows how instability can limit prioritization even when reported capacity is high.

## Introduction

Food-derived chemicals vary in their capacity to protect a probe from oxidation, and their measured activity depends on the reaction chemistry and assay conditions. The fluorescein-based oxygen radical absorbance capacity (ORAC-FL) assay quantifies probe protection against radical-induced fluorescence decay [1]. Antioxidants can have different kinetic profiles, so assay settings and the integration procedure affect the interpretation of Trolox-equivalent results [2]. A candidate that ranks highly in a particular report can therefore be difficult to compare with a compound measured under another protocol.

We sought to prioritize chemically defined food-derived compounds for experimental qualification in a prospective aqueous absorbance assay. We combined literature retrieval, compound identity checks and original-source extraction with a report-aware conditional ORAC-FL model. We assessed whether candidate placement survived model and source changes and reported rank stability alongside the underlying activity and evidence support.

## Discussion

We identified twelve compounds with stable conditional ranks spanning a wide range of molar ORAC-FL estimates. Rosmarinic acid ranked highly but depended on the source set. L-ascorbic acid had modest estimated capacity with relatively stable placement. Testing compounds across this range allows a direct experimental comparison of rank stability and absolute capacity. In the pathway matrix, 105 of 240 cells met the evidence criteria. Most reflected organism-level responses. Functional dependence and direct binding require distinct experimental evidence.

Broad screening and targeted extraction served different purposes. The search linked compounds to reports, while the model required original measurements with compatible units and a traceable source. A report identifier can group related measurements without establishing experiment-level independence. The ten-position rule was selected during development. Changes in the deletion population altered membership even when the number retained stayed constant. Rank stability does not guarantee agreement in the underlying capacities. Future studies should test the selected compounds under matched conditions and assess transfer to an absorbance assay.

## Data availability

The source data for Fig. 1 comprise the screening counts, full-text batch summary, model validation results and compound-level ranking table. The project records original observations, units, DOI identifiers and source locators. PubMed and Europe PMC records can be recovered through their public interfaces using the documented search queries. Access to raw Web of Science exports is subject to institutional licensing. The manuscript-specific analysis snapshot and source data are available from the authors for editorial and peer review, subject to these source restrictions.

## Code availability

The analysis uses Python and R. The project repository is https://github.com/Jane-huangjingyi/Antioxidants-project. The literature workflow uses run_pipeline.py with the --literature option. The manuscript instructions in 06_manuscript/README.md describe the separate figure, document and validation steps.

## References

1. Ou, B., Hampsch-Woodill, M. & Prior, R. L. Development and validation of an improved oxygen radical absorbance capacity assay using fluorescein as the fluorescent probe. J. Agric. Food Chem. 49, 4619–4626 (2001). https://doi.org/10.1021/jf010586o

2. Carvalho, J. R. B. et al. Exploiting kinetic features of ORAC assay for evaluation of radical scavenging capacity. Antioxidants 12, 505 (2023). https://doi.org/10.3390/antiox12020505

3. Page, M. J. et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. BMJ 372, n71 (2021). https://doi.org/10.1136/bmj.n71

## Figure legends

Fig. 1A-B | Literature evidence, conditional ORAC-FL ranks and candidate retention. A, Compound registration, screening and scoped verification together with the conditional-model cohort. The fitted cohort also used original evidence from earlier targeted reviews. B, left, median within-block ORAC-FL percentile, fraction of conditional-model reports with a typed standard deviation (SD), and conditional-model DOI count. Both panels in B show the twelve retained compounds and two examples on hold, rosmarinic acid and gallocatechin. In B, right, points are expanded conditional ranks. Segments show combined ranks across model scenarios and conservative whole-DOI deletion bounds. Shading indicates ten rank positions on either side of the reference, truncated at the ends of the ranking. Gallocatechin becomes unavailable in a deletion and therefore has no displayed interval. Source data list all 51 ranked compounds and retain the remaining profiles with unavailable ranks.

Fig. 1C | Antioxidant pathway evidence for twelve retained candidates. Rows show eight core redox pathways and twelve related signaling pathways. Columns follow conditional rank. The matrix distinguishes functional evidence, organism-level readouts, abstract leads, cell-only studies, integrity holds and gaps in the checked literature. Dark blue bars count the 105 eligible cells across pathways. Orange bars also count abstract and cell-only evidence. Both exclude the three held hesperetin entries in U1, U4 and U6. A blank evidence category indicates that the checked sources provided no qualifying report.
