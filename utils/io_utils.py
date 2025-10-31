"""
Data I/O utilities for loading, validating, and harmonizing GBD-style data.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# Expected schema for GBD-style data
GBD_SCHEMA = {
    'required_columns': ['year', 'metric', 'value'],
    'optional_columns': ['age', 'sex', 'country', 'location', 'cause', 'cause_name', 
                        'measure', 'location_name', 'region', 'super_region'],
    'type_mapping': {
        'year': 'int64',
        'value': 'float64',
        'age': 'str',
        'sex': 'str',
        'country': 'str',
        'location': 'str',
        'cause': 'str',
        'cause_name': 'str',
        'measure': 'str',
        'location_name': 'str',
        'region': 'str',
        'super_region': 'str',
    }
}


def load_data(file_path: str, file_type: Optional[str] = None) -> pd.DataFrame:
    """
    Load data from CSV or Excel file.
    
    Args:
        file_path: Path to the data file
        file_type: 'csv' or 'excel', if None will infer from extension
        
    Returns:
        DataFrame with loaded data
        
    Raises:
        ValueError: If file type is not supported or file cannot be read
    """
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    if file_type is None:
        file_type = path.suffix.lower()
    
    try:
        if file_type in ['.csv', 'csv']:
            df = pd.read_csv(file_path, encoding='utf-8', low_memory=False)
        elif file_type in ['.xlsx', '.xls', 'excel']:
            df = pd.read_excel(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
        
        logger.info(f"Loaded {len(df)} rows from {file_path}")
        return df
    
    except Exception as e:
        logger.error(f"Error loading file {file_path}: {str(e)}")
        raise


def validate_schema(df: pd.DataFrame, strict: bool = False) -> Tuple[bool, List[str]]:
    """
    Validate that DataFrame matches GBD schema expectations.
    
    Args:
        df: DataFrame to validate
        strict: If True, requires all required columns; if False, only checks presence
        
    Returns:
        Tuple of (is_valid, list_of_warnings)
    """
    warnings = []
    required = GBD_SCHEMA['required_columns']
    
    missing_required = [col for col in required if col not in df.columns]
    
    if missing_required:
        if strict:
            raise ValueError(f"Missing required columns: {missing_required}")
        warnings.append(f"Missing recommended columns: {missing_required}")
    
    # Check for common column name variations
    column_mapping = {
        'location': ['country', 'location_name', 'location_id'],
        'cause': ['cause_name', 'cause_id'],
        'measure': ['metric'],
        'age_group': ['age'],
    }
    
    suggested_mappings = {}
    for canonical, variants in column_mapping.items():
        if canonical not in df.columns:
            found = [v for v in variants if v in df.columns]
            if found:
                suggested_mappings[canonical] = found[0]
    
    if suggested_mappings:
        warnings.append(f"Consider renaming columns: {suggested_mappings}")
    
    is_valid = len(missing_required) == 0 if strict else True
    
    return is_valid, warnings


def harmonize_data(df: pd.DataFrame, auto_rename: bool = True) -> pd.DataFrame:
    """
    Harmonize DataFrame to standard GBD schema format.
    
    Args:
        df: DataFrame to harmonize
        auto_rename: If True, automatically rename columns based on common patterns
        
    Returns:
        Harmonized DataFrame
    """
    df = df.copy()
    
    # Standard column mappings
    rename_map = {
        'location_name': 'location',
        'location_id': 'location',
        'country_name': 'location',
        'cause_name': 'cause',
        'cause_id': 'cause',
        'metric': 'measure',
        'measure_name': 'measure',
        'age_group': 'age',
        'age_group_name': 'age',
        'sex_name': 'sex',
        'sex_id': 'sex',
    }
    
    if auto_rename:
        # Only rename if target doesn't exist
        for old_name, new_name in rename_map.items():
            if old_name in df.columns and new_name not in df.columns:
                df.rename(columns={old_name: new_name}, inplace=True)
    
    # Ensure year is integer
    if 'year' in df.columns:
        df['year'] = pd.to_numeric(df['year'], errors='coerce').astype('Int64')
    
    # Ensure value is numeric
    if 'value' in df.columns:
        df['value'] = pd.to_numeric(df['value'], errors='coerce')
    
    # Standardize categorical columns
    for col in ['sex', 'measure', 'age']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.lower()
    
    logger.info(f"Harmonized data: {df.shape}")
    return df


def get_data_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a summary dictionary of the dataset.
    
    Args:
        df: DataFrame to summarize
        
    Returns:
        Dictionary with summary statistics
    """
    summary = {
        'shape': df.shape,
        'columns': list(df.columns),
        'dtypes': df.dtypes.to_dict(),
        'missing_values': df.isnull().sum().to_dict(),
        'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024**2,
    }
    
    # Add column-specific summaries
    if 'year' in df.columns:
        summary['year_range'] = (int(df['year'].min()), int(df['year'].max()))
    
    for col in ['location', 'cause', 'measure', 'sex', 'age']:
        if col in df.columns:
            summary[f'{col}_unique_count'] = df[col].nunique()
            summary[f'{col}_values'] = sorted(df[col].dropna().unique().tolist())[:10]
    
    if 'value' in df.columns:
        summary['value_stats'] = {
            'mean': float(df['value'].mean()),
            'median': float(df['value'].median()),
            'min': float(df['value'].min()),
            'max': float(df['value'].max()),
            'std': float(df['value'].std()),
        }
    
    return summary

