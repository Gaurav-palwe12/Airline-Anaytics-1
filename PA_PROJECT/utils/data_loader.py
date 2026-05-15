"""
Data Loader Utility
Handles loading and caching of all project CSV files.
"""

import pandas as pd
import numpy as np
import streamlit as st
import os

# ─── File Paths ───────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(BASE_DIR, "Results")

FILE_MAP = {
    "preprocessed":     "airlines_preprocessed (1).csv",
    "association_rules":"association_rules_output.csv",
    "classification":   "classification_results.csv",
    "clustering":       "clustering_results.csv",
    "feature_importance":"feature_importance.csv",
}


def _path(key: str) -> str:
    return os.path.join(RESULTS_DIR, FILE_MAP[key])


def file_exists(key: str) -> bool:
    return os.path.exists(_path(key))


# ─── Cached Loaders ───────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def load_preprocessed() -> pd.DataFrame | None:
    try:
        df = pd.read_csv(_path("preprocessed"), encoding="utf-8-sig")
        df["FlightDate"] = pd.to_datetime(df["FlightDate"], errors="coerce")
        
        # Filter out flights where source and destination are the same
        if "SourceCity" in df.columns and "DestCity" in df.columns:
            df = df[df["SourceCity"] != df["DestCity"]].reset_index(drop=True)
        elif "SourceAirport" in df.columns and "DestAirport" in df.columns:
            df = df[df["SourceAirport"] != df["DestAirport"]].reset_index(drop=True)
            
        return df
    except Exception as e:
        st.warning(f"Could not load preprocessed data: {e}")
        return None


@st.cache_data(show_spinner=False)
def load_association_rules() -> pd.DataFrame | None:
    try:
        return pd.read_csv(_path("association_rules"), encoding="utf-8-sig")
    except Exception as e:
        st.warning(f"Could not load association rules: {e}")
        return None


@st.cache_data(show_spinner=False)
def load_classification() -> pd.DataFrame | None:
    try:
        df = pd.read_csv(_path("classification"), encoding="utf-8-sig")
        df = df.rename(columns={"Unnamed: 0": "Model"})
        return df
    except Exception as e:
        st.warning(f"Could not load classification results: {e}")
        return None


@st.cache_data(show_spinner=False)
def load_clustering() -> pd.DataFrame | None:
    try:
        return pd.read_csv(_path("clustering"), encoding="utf-8-sig")
    except Exception as e:
        st.warning(f"Could not load clustering results: {e}")
        return None


@st.cache_data(show_spinner=False)
def load_feature_importance() -> pd.DataFrame | None:
    try:
        return pd.read_csv(_path("feature_importance"), encoding="utf-8-sig")
    except Exception as e:
        st.warning(f"Could not load feature importance: {e}")
        return None


# ─── Status Summary ───────────────────────────────────────────────────────────

def get_file_status() -> dict:
    """Return dict of file key → (exists, path)."""
    return {k: (file_exists(k), _path(k)) for k in FILE_MAP}
