import pandas as pd
import pytest
from src.analysis import validate_data,skewness_report,anova_by_category

def frame():
    return pd.DataFrame({
      "product_id":[1,2,3,4,5,6],
      "product_name":["a","b","c","d","e","f"],
      "category":["Books","Books","Books","Tech","Tech","Tech"],
      "price":[10,20,30,40,50,60],
      "sales":[100,110,120,200,210,220],
      "rating":[4,4.2,4.1,3.8,4,4.2]
    })

def test_valid_data_passes():
    validate_data(frame())

def test_empty_data_rejected():
    with pytest.raises(ValueError,match="empty"): validate_data(pd.DataFrame())

def test_missing_column_rejected():
    with pytest.raises(ValueError,match="Missing required"): validate_data(frame().drop(columns=["sales"]))

def test_duplicate_product_id_rejected():
    df=frame(); df.loc[1,"product_id"]=1
    with pytest.raises(ValueError,match="unique"): validate_data(df)

def test_negative_price_rejected():
    df=frame(); df.loc[0,"price"]=-1
    with pytest.raises(ValueError,match="negative"): validate_data(df)

def test_rating_range_rejected():
    df=frame(); df.loc[0,"rating"]=6
    with pytest.raises(ValueError,match="between 0 and 5"): validate_data(df)

def test_skewness_report_columns():
    report=skewness_report(frame())
    assert {"column","skewness","shape"}.issubset(report.columns)

def test_anova_returns_p_value():
    result=anova_by_category(frame())
    assert 0 <= result["p_value"] <= 1
    assert "f_statistic" in result
