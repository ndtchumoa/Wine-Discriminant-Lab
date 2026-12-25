# Wine Discriminant Lab

**How many chemical measurements are enough to distinguish three wine cultivars?**

This study will compare a five-measurement classifier with a model using all 13 UCI Wine features. The main question is whether a smaller panel can reach 95% accuracy while keeping errors low for each cultivar.

**Status** · Research design. This first commit contains the study protocol and delivery plan. No model or app has been released.

[Đề cương nghiên cứu bằng tiếng Việt](docs/research-plan.vi.md) · [Implementation roadmap](docs/roadmap.md) · [Dataset specification](data/README.md)

## Why five measurements?

An exploratory leave-one-out run on 178 samples gave 173 correct predictions with five features and 176 with all 13. The five features were flavanoids, proline, OD280/OD315, alcohol and color intensity. The panel size was chosen after inspecting the curve. These figures motivate the study and may be optimistic.

| Question | Planned evidence |
| --- | --- |
| Which cultivars overlap? | Fisher LD1/LD2 projection alongside PCA and class-level errors |
| Which measurements survive resampling? | Selection frequencies and paired predictions across held-out folds |
| When does a decision change? | Posterior probabilities and a user-defined misclassification cost matrix |

## Background

This independent extension builds on the [MI4020 group project](https://github.com/tduyen2706/Phantichsolieu) and Johnson & Wichern, *Applied Multivariate Statistical Analysis*, 6th ed., chapter 11. The lab will use the [original UCI Wine data](https://doi.org/10.24432/C5PC7J). No course files or data are bundled here.
