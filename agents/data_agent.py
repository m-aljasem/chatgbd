"""
Data Cleaning Agent for autonomous data preprocessing and harmonization.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
import logging
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain.tools import Tool
from langchain.memory import ConversationBufferMemory

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from utils.io_utils import load_data, validate_schema, harmonize_data, get_data_summary
from utils.cleaning_utils import (
    detect_missing_values, impute_values, standardize_columns, 
    detect_anomalies, create_cleaning_log
)

logger = logging.getLogger(__name__)


class DataCleaningAgent:
    """
    Autonomous agent for data cleaning and preprocessing.
    """
    
    def __init__(self, model_name: str = "gpt-3.5-turbo", temperature: float = 0.1,
                 api_key: Optional[str] = None):
        """
        Initialize the Data Cleaning Agent.
        
        Args:
            model_name: Name of the LLM model to use
            temperature: Temperature for LLM generation
            api_key: OpenAI API key (or set OPENAI_API_KEY env var)
        """
        self.model_name = model_name
        self.temperature = temperature
        self.api_key = api_key
        self.llm = None
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        self.agent_executor = None
        self._initialize_agent()
    
    def _initialize_agent(self):
        """Initialize the LangChain agent with tools."""
        try:
            if self.api_key:
                self.llm = ChatOpenAI(
                    model=self.model_name,
                    temperature=self.temperature,
                    api_key=self.api_key
                )
            else:
                self.llm = ChatOpenAI(
                    model=self.model_name,
                    temperature=self.temperature
                )
        except Exception as e:
            logger.warning(f"Could not initialize OpenAI LLM: {e}. Agent will use rule-based methods.")
            self.llm = None
    
    def _create_tools(self) -> List[Tool]:
        """Create tools for the agent."""
        tools = [
            Tool(
                name="detect_missing_values",
                func=lambda df: str(detect_missing_values(df) if isinstance(df, pd.DataFrame) else {}),
                description="Detect and summarize missing values in the dataset"
            ),
            Tool(
                name="standardize_columns",
                func=lambda df: str(standardize_columns(df) if isinstance(df, pd.DataFrame) else (df, {}))[0],
                description="Standardize categorical columns by trimming and normalizing"
            ),
            Tool(
                name="detect_anomalies",
                func=lambda df, col: str(detect_anomalies(df, col) if isinstance(df, pd.DataFrame) else df),
                description="Detect statistical anomalies in numeric columns"
            ),
        ]
        return tools
    
    def clean_dataframe(self, df: pd.DataFrame, 
                       auto_clean: bool = True) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Clean and harmonize a DataFrame autonomously.
        
        Args:
            df: DataFrame to clean
            auto_clean: If True, automatically performs cleaning operations
            
        Returns:
            Tuple of (cleaned DataFrame, cleaning log)
        """
        df_before = df.copy()
        operations = []
        log = {}
        
        try:
            # Step 1: Validate schema
            is_valid, warnings = validate_schema(df, strict=False)
            log['validation'] = {'is_valid': is_valid, 'warnings': warnings}
            logger.info(f"Schema validation: {is_valid}")
            
            # Step 2: Harmonize data structure
            df = harmonize_data(df, auto_rename=True)
            operations.append("harmonize_data")
            
            # Step 3: Detect issues
            missing_report = detect_missing_values(df)
            log['missing_values'] = missing_report
            
            # Step 4: Standardize columns
            if auto_clean:
                df, std_changes = standardize_columns(df)
                operations.append("standardize_columns")
                log['standardization'] = std_changes
                
                # Step 5: Impute missing values if needed
                if missing_report['missing_counts']:
                    # Only impute value column, drop rows with missing key identifiers
                    if 'value' in df.columns and df['value'].isnull().sum() > 0:
                        df = impute_values(df, strategy='forward_fill', columns=['value'])
                        operations.append("impute_values")
                    
                    # Drop rows with missing critical columns
                    critical_cols = ['year', 'measure']
                    missing_critical = df[critical_cols].isnull().any(axis=1)
                    if missing_critical.sum() > 0:
                        df = df[~missing_critical]
                        operations.append("drop_rows_missing_critical")
            
            # Step 6: Detect anomalies
            if 'value' in df.columns:
                df = detect_anomalies(df, column='value', method='iqr')
                anomaly_count = df['is_anomaly'].sum()
                log['anomalies'] = {
                    'count': int(anomaly_count),
                    'percentage': float((anomaly_count / len(df)) * 100)
                }
            
            # Create final log
            cleaning_log = create_cleaning_log(df_before, df, operations)
            cleaning_log.update(log)
            
            logger.info(f"Data cleaning completed. Operations: {operations}")
            
            return df, cleaning_log
            
        except Exception as e:
            logger.error(f"Error during data cleaning: {str(e)}")
            return df, {'error': str(e), 'operations': operations}
    
    def generate_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate a comprehensive summary of the cleaned dataset.
        
        Args:
            df: DataFrame to summarize
            
        Returns:
            Dictionary with summary statistics
        """
        summary = get_data_summary(df)
        
        # Add cleaning insights
        if 'is_anomaly' in df.columns:
            summary['anomaly_count'] = int(df['is_anomaly'].sum())
        
        return summary

