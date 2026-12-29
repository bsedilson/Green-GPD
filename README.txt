BIOMASS BENCHMARK AND SENSITIVITY — REPRODUCIBILITY PACKAGE
28 December 2026
Manuscript: Beyond Gross Domestic Product: Climate and Natural Capital Indicators for Sustainable Development in Brazilian States (2003–2023)

SOURCES (downloaded 28 Dec 2026)
MapBiomas Collection 10.1 municipal-state-biome coverage:
https://doi.org/10.58053/MapBiomas/SJZOLT
Direct Dataverse download: https://data.mapbiomas.org/api/access/datafile/535
File: MAPBIOMAS_BRAZIL-COVERAGE_STATISTICS-COL.10.1-MUNICIPALITIES_STATES_BIOMES.xlsx
SHA-256: 96504305146d55d48c316887aaa65c66e89b08d1c54db58442511c75aad5594d
SFB IFN field-based living-tree biomass data (2011–2024):
https://dados.florestal.gov.br/pt_BR/dataset/painel-de-biomassa-e-carbono
Direct download: https://dados.florestal.gov.br/dataset/2d579a3b-29f7-41af-b35c-8fb8f51ef819/resource/06203c8a-c13e-498c-8804-f32e991c17ba/download/dadosabertos_dadosbiomassa_painelbiomassacarbono_snif_fonte_ifn_sfb.csv
SHA-256: 8f4dbd3c22904632447796d39ee575f60ea36ce483a3e5f3849ddff762c1cc6e
Both original source files are public and available from the cited services, not included here. The included aggregated land-area input is an exact aggregation of the downloaded workbook for 2003–2023 (943 state–biome–terminal-class keys and 78,818 municipality-level rows). No coordinates from the SFB sample are included.

RUN (Python 3; libraries pandas, numpy, scipy, openpyxl)
python reproduce.py --areas aggregated_areas.csv --ifn <downloaded IFN CSV> --out results
Or run from the precise source workbook:
python reproduce.py --mapbiomas <downloaded MapBiomas XLSX> --ifn <downloaded IFN CSV> --out results

OUTPUTS INCLUDED
ifn_benchmarks.csv — area-weighted reference means, cluster counts, bootstrapped parameter ranges and % original/reference deviation.
national_scenarios.csv — annual aggregate monetary scenario (BRL).
state_scenarios.csv — annual state monetary scenarios (BRL).
scenario_state_biome_class_year.csv — annual state–biome–class areas, each scenario coefficient, dry biomass tonnes and value in BRL. Missing coefficients for excluded terminal classes remain blank, not observed zeros. 
aggregated_areas.csv — areas in hectares, 2003–2023.
reproduce.py — exact replication workflow. The random seed is 20261228; 2,000 cluster bootstrap draws per stratum.
The analysis retains the original coefficient where no compatible IFN stratum (at least 30 distinct sample clusters) was available, including Pantanal. IFN benchmark is partial, approximate, conditional on observed sample and AGB_Chave allometry; no official design-based confidence intervals, remote-sensing validation or historical stock validation are claimed. Lower and upper scenarios are deterministic parameter stress tests, not joint confidence bounds.

FIGURE 4
plot_biomass.py — generates the two-panel manuscript Figure 4 (endpoint scenario valuations and relative annual change; requires matplotlib, pandas, numpy).
Run: python plot_biomass.py --csv national_scenarios.csv --output Figure_4_biomass.png
The field-informed comparison replaces only the 9 matched IFN strata. Absolute bars use a zero-based axis; the annual index is normalized separately to 2003 = 100 for each series. No numeric scenario result has changed. The script is also compatible with national_scenarios.csv produced by reproduce.py.
