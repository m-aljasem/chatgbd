"""
Data cleaning utilities for detecting and handling missing values, inconsistencies, and anomalies.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import logging

logger = logging.getLogger(__name__)


def detect_missing_values(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Detect and summarize missing values in the dataset.
    
    Args:
        df: DataFrame to analyze
        
    Returns:
        Dictionary with missing value statistics and recommendations
    """
    missing = df.isnull().sum()
    missing_pct = (missing / len(df)) * 100
    
    result = {
        'missing_counts': missing[missing > 0].to_dict(),
        'missing_percentages': missing_pct[missing_pct > 0].to_dict(),
        'total_missing_rows': df.isnull().any(axis=1).sum(),
        'recommendations': []
    }
    
    # Generate recommendations
    if 'value' in df.columns and df['value'].isnull().sum() > 0:
        result['recommendations'].append(
            "Missing values in 'value' column detected. Consider interpolation or forward-fill."
        )
    
    if 'year' in df.columns and df['year'].isnull().sum() > 0:
        result['recommendations'].append(
            "Missing values in 'year' column detected. These rows should be removed."
        )
    
    for col in ['location', 'cause', 'measure']:
        if col in df.columns and df[col].isnull().sum() > 0:
            result['recommendations'].append(
                f"Missing values in '{col}' column detected. Consider backfilling from similar rows."
            )
    
    logger.info(f"Detected {result['total_missing_rows']} rows with missing values")
    return result


def impute_values(df: pd.DataFrame, strategy: str = 'forward_fill', 
                  columns: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Impute missing values using specified strategy.
    
    Args:
        df: DataFrame to impute
        strategy: 'forward_fill', 'backward_fill', 'mean', 'median', 'zero', or 'drop'
        columns: Specific columns to impute, if None imputes all numeric columns
        
    Returns:
        DataFrame with imputed values
    """
    df = df.copy()
    
    if columns is None:
        columns = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if strategy == 'forward_fill':
        df[columns] = df[columns].ffill()
    elif strategy == 'backward_fill':
        df[columns] = df[columns].bfill()
    elif strategy == 'mean':
        for col in columns:
            if df[col].dtype in [np.float64, np.int64]:
                df[col].fillna(df[col].mean(), inplace=True)
    elif strategy == 'median':
        for col in columns:
            if df[col].dtype in [np.float64, np.int64]:
                df[col].fillna(df[col].median(), inplace=True)
    elif strategy == 'zero':
        df[columns] = df[columns].fillna(0)
    elif strategy == 'drop':
        df = df.dropna(subset=columns)
    else:
        raise ValueError(f"Unknown imputation strategy: {strategy}")
    
    logger.info(f"Imputed missing values using strategy: {strategy}")
    return df


def standardize_columns(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, List[str]]]:
    """
    Standardize categorical columns by trimming whitespace and normalizing case.
    
    Args:
        df: DataFrame to standardize
        
    Returns:
        Tuple of (standardized DataFrame, mapping of changes)
    """
    df = df.copy()
    changes = {}
    
    # Standardize categorical columns
    for col in ['location', 'cause', 'measure', 'sex', 'age', 'region', 'super_region']:
        if col in df.columns:
            original_values = df[col].dropna().unique().tolist()
            df[col] = df[col].astype(str).str.strip().str.lower()
            new_values = df[col].dropna().unique().tolist()
            
            if set(original_values) != set(new_values):
                changes[col] = {
                    'original': sorted(original_values),
                    'standardized': sorted(new_values)
                }
    
    logger.info(f"Standardized {len(changes)} columns")
    return df, changes


def detect_anomalies(df: pd.DataFrame, column: str = 'value', 
                     method: str = 'iqr') -> pd.DataFrame:
    """
    Detect anomalies in numeric columns using statistical methods.
    
    Args:
        df: DataFrame to analyze
        column: Column name to check for anomalies
        method: 'iqr' (Interquartile Range) or 'zscore'
        
    Returns:
        DataFrame with boolean 'is_anomaly' column added
    """
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found in DataFrame")
    
    df = df.copy()
    
    if method == 'iqr':
        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        df['is_anomaly'] = (df[column] < lower_bound) | (df[column] > upper_bound)
    
    elif method == 'zscore':
        mean = df[column].mean()
        std = df[column].std()
        df['is_anomaly'] = abs(df[column] - mean) > 3 * std
    
    else:
        raise ValueError(f"Unknown method: {method}")
    
    anomaly_count = df['is_anomaly'].sum()
    logger.info(f"Detected {anomaly_count} anomalies in column '{column}' using method '{method}'")
    
    return df


def create_cleaning_log(df_before: pd.DataFrame, df_after: pd.DataFrame,
                       operations: List[str]) -> Dict[str, Any]:
    """
    Create a log of cleaning operations performed.
    
    Args:
        df_before: DataFrame before cleaning
        df_after: DataFrame after cleaning
        operations: List of operations performed
        
    Returns:
        Dictionary with cleaning log details
    """
    log = {
        'operations': operations,
        'rows_before': len(df_before),
        'rows_after': len(df_after),
        'rows_removed': len(df_before) - len(df_after),
        'columns_before': list(df_before.columns),
        'columns_after': list(df_after.columns),
    }
    
    if 'value' in df_before.columns and 'value' in df_after.columns:
        log['missing_values_before'] = df_before['value'].isnull().sum()
        log['missing_values_after'] = df_after['value'].isnull().sum()
    
    return log

