from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict

import pandas as pd
import streamlit as st


BASE_DIR = Path(__file__).resolve().parents[2]


@st.cache_data
def _load_training_frame() -> pd.DataFrame:
    return pd.read_csv(BASE_DIR / "Data" / "processed" / "X_train.csv")


@st.cache_data
def _load_training_frames() -> tuple[pd.DataFrame, pd.DataFrame]:
    x_train = pd.read_csv(BASE_DIR / "Data" / "processed" / "X_train.csv")
    x_train_fe = pd.read_csv(BASE_DIR / "Data" / "processed" / "X_train_fe.csv")
    return x_train, x_train_fe


def _derive_one_hot_category(row: pd.Series, prefix: str) -> str:
    cols = [col for col in row.index if col.startswith(prefix)]
    for col in cols:
        if row.get(col) == 1:
            return col.replace(prefix, "").strip()
    return "Unknown"


@dataclass
class WOEMaps:
    grade: Dict[str, float]
    sub_grade: Dict[str, float]
    purpose: Dict[str, float]
    home_ownership: Dict[str, float]
    verification_status: Dict[str, float]
    defaults: Dict[str, float]
    feature_3_median: float


@st.cache_data
def build_woe_maps() -> WOEMaps:
    x_train, x_train_fe = _load_training_frames()

    if len(x_train) != len(x_train_fe):
        x_train = x_train.reset_index(drop=True)
        x_train_fe = x_train_fe.reset_index(drop=True)

    x_train = x_train.reset_index(drop=True)
    x_train_fe = x_train_fe.reset_index(drop=True)

    derived = pd.DataFrame()
    derived["purpose"] = x_train.apply(lambda r: _derive_one_hot_category(r, "purpose_"), axis=1)
    derived["home_ownership"] = x_train.apply(lambda r: _derive_one_hot_category(r, "home_ownership_"), axis=1)
    derived["verification_status"] = x_train.apply(lambda r: _derive_one_hot_category(r, "verification_status_"), axis=1)

    mapping = {}
    defaults = {}

    grade_values = sorted(x_train["grade"].dropna().unique())
    grade_labels = list("ABCDEFG")
    grade_to_numeric = dict(zip(grade_labels, grade_values))
    grade_woe_by_numeric = x_train_fe.groupby(x_train["grade"])["grade_WOE"].mean().to_dict()
    defaults["grade"] = float(x_train_fe["grade_WOE"].median())
    mapping["grade"] = {
        label: grade_woe_by_numeric.get(num, defaults["grade"])
        for label, num in grade_to_numeric.items()
    }

    sub_grade_values = sorted(x_train["sub_grade"].dropna().unique())
    prefixes = list("ABCDEFG")
    suffixes = ["1", "2", "3", "4", "5"]
    sub_grade_labels = [f"{p}{s}" for p in prefixes for s in suffixes]
    sub_grade_to_numeric = dict(zip(sub_grade_labels, sub_grade_values))
    sub_grade_woe_by_numeric = x_train_fe.groupby(x_train["sub_grade"])["sub_grade_WOE"].mean().to_dict()
    defaults["sub_grade"] = float(x_train_fe["sub_grade_WOE"].median())
    mapping["sub_grade"] = {
        label: sub_grade_woe_by_numeric.get(num, defaults["sub_grade"])
        for label, num in sub_grade_to_numeric.items()
    }

    for key, woe_col in [
        ("purpose", "purpose_WOE"),
        ("home_ownership", "home_ownership_WOE"),
        ("verification_status", "verification_status_WOE"),
    ]:
        values = pd.concat([derived[key], x_train_fe[woe_col]], axis=1)
        values.columns = ["category", "woe"]
        mapping[key] = values.groupby("category")["woe"].mean().to_dict()
        defaults[key] = float(x_train_fe[woe_col].median())

    feature_3_series = x_train_fe.get("feature_3")
    feature_3_median = float(feature_3_series.median()) if feature_3_series is not None else 0.0

    return WOEMaps(
        grade=mapping["grade"],
        sub_grade=mapping["sub_grade"],
        purpose=mapping["purpose"],
        home_ownership=mapping["home_ownership"],
        verification_status=mapping["verification_status"],
        defaults=defaults,
        feature_3_median=feature_3_median,
    )


@st.cache_data
def build_feature_template() -> tuple[list[str], dict[str, float]]:
    x_train = _load_training_frame()
    medians = x_train.median(numeric_only=True).to_dict()
    return list(x_train.columns), medians


def _encode_grade(value: str | int | float, default: float) -> float:
    mapping = {k: i for i, k in enumerate(["A", "B", "C", "D", "E", "F", "G"])}
    if isinstance(value, str):
        return float(mapping.get(value.strip().upper(), default))
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(default)


def _encode_sub_grade(value: str | int | float, default: float) -> float:
    prefixes = ["A", "B", "C", "D", "E", "F", "G"]
    suffixes = ["1", "2", "3", "4", "5"]
    mapping = {f"{p}{s}": i for i, (p, s) in enumerate((p, s) for p in prefixes for s in suffixes)}
    if isinstance(value, str):
        return float(mapping.get(value.strip().upper(), default))
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(default)


def _encode_emp_length(value: str | int | float, default: float) -> float:
    if isinstance(value, str):
        cleaned = value.replace("years", "").replace("year", "").strip()
        if cleaned == "< 1":
            return 0.0
        if cleaned.startswith("10+"):
            return 10.0
        try:
            return float(cleaned)
        except ValueError:
            return float(default)
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(default)


def _encode_term(value: str | int | float, default: float) -> float:
    if isinstance(value, str):
        cleaned = value.replace("months", "").strip()
        try:
            return float(cleaned)
        except ValueError:
            return float(default)
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(default)


def engineer_features(raw: dict) -> pd.DataFrame:
    columns, medians = build_feature_template()
    row = {col: float(medians.get(col, 0.0)) for col in columns}

    for col in columns:
        if col.startswith("home_ownership_") or col.startswith("verification_status_") or col.startswith("purpose_"):
            row[col] = 0.0

    if "loan_amnt" in row:
        row["loan_amnt"] = float(raw.get("loan_amnt", row["loan_amnt"]))
    if "funded_amnt" in row:
        row["funded_amnt"] = float(raw.get("funded_amnt", row["funded_amnt"]))
    if "term" in row:
        row["term"] = _encode_term(raw.get("term", row["term"]), row["term"])
    if "int_rate" in row:
        row["int_rate"] = float(raw.get("int_rate", row["int_rate"]))
    if "installment" in row:
        row["installment"] = float(raw.get("installment", row["installment"]))
    if "annual_inc" in row:
        row["annual_inc"] = float(raw.get("annual_inc", row["annual_inc"]))
    if "dti" in row:
        row["dti"] = float(raw.get("dti", row["dti"]))
    if "delinq_2yrs" in row:
        row["delinq_2yrs"] = float(raw.get("delinq_2yrs", row["delinq_2yrs"]))
    if "inq_last_6mths" in row:
        row["inq_last_6mths"] = float(raw.get("inq_last_6mths", row["inq_last_6mths"]))
    if "open_acc" in row:
        row["open_acc"] = float(raw.get("open_acc", row["open_acc"]))
    if "pub_rec" in row:
        row["pub_rec"] = float(raw.get("pub_rec", row["pub_rec"]))
    if "revol_bal" in row:
        row["revol_bal"] = float(raw.get("revol_bal", row["revol_bal"]))
    if "revol_util" in row:
        row["revol_util"] = float(raw.get("revol_util", row["revol_util"]))
    if "total_acc" in row:
        row["total_acc"] = float(raw.get("total_acc", row["total_acc"]))
    if "credit_history_years" in row:
        row["credit_history_years"] = float(raw.get("credit_history_years", row["credit_history_years"]))

    if "grade" in row:
        row["grade"] = _encode_grade(raw.get("grade", row["grade"]), row["grade"])
    if "sub_grade" in row:
        row["sub_grade"] = _encode_sub_grade(raw.get("sub_grade", row["sub_grade"]), row["sub_grade"])
    if "emp_length" in row:
        row["emp_length"] = _encode_emp_length(raw.get("emp_length", row["emp_length"]), row["emp_length"])

    purpose = str(raw.get("purpose", "")).strip()
    if purpose:
        col = f"purpose_{purpose}"
        if col in row:
            row[col] = 1.0

    home_ownership = str(raw.get("home_ownership", "")).strip()
    if home_ownership:
        col = f"home_ownership_{home_ownership}"
        if col in row:
            row[col] = 1.0

    verification_status = str(raw.get("verification_status", "")).strip()
    if verification_status:
        col = f"verification_status_{verification_status}"
        if col in row:
            row[col] = 1.0

    return pd.DataFrame([row], columns=columns)


def engineer_features_woe(raw: dict) -> pd.DataFrame:
    maps = build_woe_maps()

    grade = str(raw.get("grade", "Unknown"))
    sub_grade = str(raw.get("sub_grade", "Unknown"))
    purpose = str(raw.get("purpose", "Unknown"))
    home_ownership = str(raw.get("home_ownership", "Unknown"))
    verification_status = str(raw.get("verification_status", "Unknown"))

    feature_3_value = raw.get("feature_3")
    if feature_3_value is None:
        feature_3_value = raw.get("dti", maps.feature_3_median)

    data = {
        "grade_WOE": maps.grade.get(grade, maps.defaults["grade"]),
        "sub_grade_WOE": maps.sub_grade.get(sub_grade, maps.defaults["sub_grade"]),
        "purpose_WOE": maps.purpose.get(purpose, maps.defaults["purpose"]),
        "home_ownership_WOE": maps.home_ownership.get(home_ownership, maps.defaults["home_ownership"]),
        "verification_status_WOE": maps.verification_status.get(verification_status, maps.defaults["verification_status"]),
        "open_acc": float(raw.get("open_acc", 0)),
        "feature_3": float(feature_3_value),
    }

    return pd.DataFrame([data])


def required_input_columns() -> list[str]:
    return [
        "loan_amnt",
        "term",
        "purpose",
        "int_rate",
        "installment",
        "annual_inc",
        "dti",
        "emp_length",
        "home_ownership",
        "verification_status",
        "grade",
        "sub_grade",
        "revol_util",
        "revol_bal",
        "open_acc",
        "total_acc",
        "pub_rec",
        "credit_history_years",
    ]
