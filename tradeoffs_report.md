# Trade-offs report

- Scatter plots reveal association and trend, not causation.
- Boxplots show medians, IQR and potential outliers; they do not alone prove skewness.
- Numerical skewness is calculated separately and interpreted using a practical ±0.5 threshold.
- One-way ANOVA tests whether category mean sales are equal; a significant result means at least one group mean differs, not which one.
- ANOVA assumes independent observations, approximately normal residuals within groups, and equal variances. Check assumptions; consider Welch ANOVA when variances differ.
- Large sample sizes can make tiny differences statistically significant; report effect sizes and confidence intervals in production.
