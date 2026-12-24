# BEVI / COVID-period survey analysis

Reproducible **pandas + scipy + seaborn** pipeline for longitudinal survey data: stratify responses into Pre-COVID, COVID, and Post-COVID windows, compute grouped descriptive stats, correlation structure by period and gender, and export publication-style figures.

## Pipeline

```mermaid
flowchart LR
  XLSX[Excel survey export] --> Load[pandas read_excel]
  Load --> Period[FinishOnUtc to period bucket]
  Period --> Stats[groupby stats + scipy correlations]
  Stats --> Plots[seaborn / matplotlib PNGs]
```

| Step | Module behavior |
| --- | --- |
| Ingest | `openpyxl` backend; column contract documented below |
| Features | Age, time abroad, interest in intercultural learning, gender |
| Segmentation | Three COVID-era buckets from completion timestamp |
| Inference | Pearson/Spearman-style correlation summaries per stratum |
| Output | Console tables + histograms and regression scatter facets |

## Expected columns

- `FinishOnUtc` (datetime completion)
- `Age`, `TimeInAnotherCountry`, `InterestInInternationalOrInterculturalLearning`, `Gender`

Supply the workbook path when invoking the script. Missing or invalid completion timestamps are rejected before period grouping. Gender-stratified plots and regression summaries use the observed nonmissing categories only; an absent category does not invalidate the workbook.

## Run

```bash
pip install pandas numpy seaborn matplotlib scipy openpyxl
python bevi_analysis.py "survey-export.xlsx"
```

Artifacts in-repo: distribution and scatter PNGs keyed by COVID period and gender.

## Stack

Python 3, pandas, NumPy, SciPy, seaborn, matplotlib. No web layer; notebook-style script suitable for batch re-runs on new survey waves.

## License

MIT
