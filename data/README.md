# UCI Wine input contract

Source: S. Aeberhard and M. Forina, [Wine](https://archive.ics.uci.edu/dataset/109/wine), UCI Machine Learning Repository, [DOI](https://doi.org/10.24432/C5PC7J), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The planned importer will fetch the original archive, record its SHA-256 digest and retrieval date, then parse the headerless wine.data in source order. Record column renaming and any subsequent transformations in a manifest.

- 178 rows. First field is categorical class 1, 2 or 3 with counts 59, 71 and 48.
- Ordered numeric inputs: alcohol, malic_acid, ash, alcalinity_of_ash, magnesium, total_phenols, flavanoids, nonflavanoid_phenols, proanthocyanins, color_intensity, hue, od280_od315, proline.
- Reject missing or nonfinite input. Report duplicates and stop on unexpected schema or class counts.
- Keep row numbers only for joining predictions. Source rows are ordered by class. Exclude IDs, labels, flags and split keys using an explicit feature allowlist.
- Preserve all rows in the primary benchmark. Never filter held-out rows by their label or outlier status.

The labels encode cultivars. They convey no quality ranking. The study has no assay prices or external validation cohort.
