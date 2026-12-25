# Delivery roadmap

| Milestone | Deliverable | Acceptance check |
| --- | --- | --- |
| M1 · Data (complete) | Python project, locked environment, UCI importer, data audit, pytest CI | Clean checkout reproduces the 178 × 13 feature matrix. ID leakage test passes. |
| M2 · Discrimination | PCA and Fisher plots, NumPy LDA/QDA, APER and LOOCV notebook | Compare scores and predictions against library equivalents under matched conventions. |
| M3 · Model comparison | Shared split manifest, out-of-fold predictions, metrics by class | Each model predicts each row once per repeat. No train/test overlap. |
| M4 · Feature budget | Nested selection, stability plot and paired error table | Report fixed 5 vs 13 and adaptively chosen sizes separately, including missed targets. |
| M5 · Decisions | Bayes loss simulator and probability checks | Uniform error costs reproduce maximum-posterior decisions. |
| M6 · Release | Streamlit demo, reproducible report and limitations | Dashboard numbers match saved evaluation tables. Document data provenance and licensing before release. |

## Planned layout

- wine_lab/ — ingestion, projections, estimators, selection, evaluation and costs
- notebooks/ — numbered analyses using the shared library
- tests/ — schema, numerical agreement, leakage and decision tests
- reports/ — generated tables, figures and study narrative
- app/ — overview, data explorer, discriminant space, model comparison, feature budget, prediction and cost simulator

Use Python, NumPy, SciPy, pandas, scikit-learn, Plotly, Streamlit and pytest. Keep the app separate from model fitting. Record the data digest, package versions, seed and commit with each experiment.
