from __future__ import annotations
import json, time
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

REQUIRED=["product_id","product_name","category","price","sales","rating"]

def validate_data(df: pd.DataFrame) -> None:
    if not isinstance(df,pd.DataFrame) or df.empty:
        raise ValueError("Input dataset is empty.")
    missing=[c for c in REQUIRED if c not in df.columns]
    if missing: raise ValueError(f"Missing required columns: {', '.join(missing)}")
    if df["product_id"].isna().any() or df["product_id"].duplicated().any():
        raise ValueError("product_id must be non-null and unique.")
    for col in ["price","sales","rating"]:
        df[col]=pd.to_numeric(df[col],errors="coerce")
    if df[["price","sales","rating"]].isna().any().any():
        raise ValueError("price, sales and rating must be numeric and non-null.")
    if not np.isfinite(df[["price","sales","rating"]].to_numpy()).all():
        raise ValueError("Numeric columns must contain finite values.")
    if (df["price"]<0).any() or (df["sales"]<0).any():
        raise ValueError("price and sales cannot be negative.")
    if not df["rating"].between(0,5).all():
        raise ValueError("rating must be between 0 and 5.")
    if df["category"].astype(str).str.strip().eq("").any():
        raise ValueError("category cannot be blank.")

def skewness_report(df: pd.DataFrame) -> pd.DataFrame:
    rows=[]
    for col in ["price","sales","rating"]:
        x=df[col].dropna()
        skew=float(x.skew()) if len(x)>2 else float("nan")
        label="right-skewed" if skew>0.5 else ("left-skewed" if skew < -0.5 else "approximately symmetric")
        rows.append({"column":col,"mean":float(x.mean()),"median":float(x.median()),
                     "standard_deviation":float(x.std()),"skewness":skew,"shape":label})
    return pd.DataFrame(rows)

def anova_by_category(df: pd.DataFrame, alpha: float=0.05) -> dict:
    groups=[g["sales"].to_numpy() for _,g in df.groupby("category") if len(g)>1]
    names=[name for name,g in df.groupby("category") if len(g)>1]
    if len(groups)<2: raise ValueError("ANOVA requires at least two categories with two or more observations.")
    f_stat,p_value=stats.f_oneway(*groups)
    return {"groups":names,"f_statistic":float(f_stat),"p_value":float(p_value),
            "alpha":alpha,"significant":bool(p_value<alpha),
            "interpretation":"At least one category mean differs statistically." if p_value<alpha else "Insufficient evidence of a category mean difference."}

def run_analysis(input_csv:str, output_dir:str, record_limit:int, alpha:float) -> dict:
    start=time.perf_counter()
    path=Path(input_csv)
    if not path.exists(): raise FileNotFoundError(f"Input CSV not found: {path}")
    df=pd.read_csv(path)
    if len(df)>record_limit: df=df.head(record_limit).copy()
    validate_data(df)
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)

    # Scatter trend
    plt.figure(figsize=(9,6))
    sns.scatterplot(data=df,x="price",y="sales",hue="category",alpha=.55,s=22)
    sns.regplot(data=df,x="price",y="sales",scatter=False,color="black",line_kws={"linewidth":1.5})
    plt.title("Product Price vs Sales – Scatter Trend")
    plt.tight_layout(); plt.savefig(out/"scatter_trend.png",dpi=150); plt.close()

    # Boxplots for outlier and skew inspection
    fig,axes=plt.subplots(1,2,figsize=(12,5))
    sns.boxplot(data=df,x="category",y="price",ax=axes[0])
    axes[0].tick_params(axis="x",rotation=35); axes[0].set_title("Price by Category")
    sns.boxplot(data=df,x="category",y="sales",ax=axes[1])
    axes[1].tick_params(axis="x",rotation=35); axes[1].set_title("Sales by Category")
    fig.tight_layout(); fig.savefig(out/"category_boxplots.png",dpi=150); plt.close(fig)

    skew=skewness_report(df)
    skew.to_csv(out/"skewness_report.csv",index=False)
    anova=anova_by_category(df,alpha)
    (out/"anova_results.json").write_text(json.dumps(anova,indent=2),encoding="utf-8")
    elapsed=time.perf_counter()-start
    metrics={"records_processed":int(len(df)),"elapsed_seconds":round(elapsed,6),
             "records_per_second":round(len(df)/elapsed,2) if elapsed else None,
             "anova_p_value":anova["p_value"],"anova_significant":anova["significant"]}
    (out/"benchmark.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8")
    (out/"tradeoffs_report.md").write_text(
"""# Trade-offs report

- Scatter plots reveal association and trend, not causation.
- Boxplots show medians, IQR and potential outliers; they do not alone prove skewness.
- Numerical skewness is calculated separately and interpreted using a practical ±0.5 threshold.
- One-way ANOVA tests whether category mean sales are equal; a significant result means at least one group mean differs, not which one.
- ANOVA assumes independent observations, approximately normal residuals within groups, and equal variances. Check assumptions; consider Welch ANOVA when variances differ.
- Large sample sizes can make tiny differences statistically significant; report effect sizes and confidence intervals in production.
""",encoding="utf-8")
    return metrics
