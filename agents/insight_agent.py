"""
Insight Agent for natural-language querying and analysis.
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
from langchain.schema import HumanMessage, AIMessage

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from agents.viz_agent import VisualizationAgent
from utils.io_utils import get_data_summary

logger = logging.getLogger(__name__)


class InsightAgent:
    """
    Agent for answering natural-language questions about the data.
    """
    
    def __init__(self, df: Optional[pd.DataFrame] = None,
                 model_name: str = "gpt-3.5-turbo",
                 temperature: float = 0.3,
                 api_key: Optional[str] = None):
        """
        Initialize the Insight Agent.
        
        Args:
            df: DataFrame to analyze
            model_name: Name of the LLM model to use
            temperature: Temperature for LLM generation
            api_key: OpenAI API key (or set OPENAI_API_KEY env var)
        """
        self.df = df
        self.model_name = model_name
        self.temperature = temperature
        self.api_key = api_key
        self.llm = None
        self.viz_agent = VisualizationAgent()
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize the LLM."""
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
            logger.info(f"Initialized LLM: {self.model_name}")
        except Exception as e:
            logger.warning(f"Could not initialize OpenAI LLM: {e}. Will use rule-based methods.")
            self.llm = None
    
    def set_dataframe(self, df: pd.DataFrame):
        """Set or update the DataFrame to analyze."""
        self.df = df.copy()
        logger.info(f"Updated DataFrame: {df.shape}")
    
    def _create_python_tool(self) -> Tool:
        """Create a tool for executing Python code."""
        def safe_execute_python(code: str) -> str:
            """Safely execute Python code with access to dataframe."""
            try:
                # Create a safe execution environment
                safe_dict = {
                    'pd': pd,
                    'np': np,
                    'df': self.df.copy() if self.df is not None else pd.DataFrame(),
                    'len': len,
                    'sum': sum,
                    'max': max,
                    'min': min,
                    'mean': lambda x: np.mean(x) if hasattr(x, '__iter__') else x,
                }
                
                # Execute code
                exec(f"result = {code}", {"__builtins__": {}}, safe_dict)
                result = safe_dict.get('result', 'No result returned')
                
                if isinstance(result, pd.DataFrame):
                    return result.to_string()
                elif isinstance(result, (pd.Series, np.ndarray)):
                    return str(result)
                else:
                    return str(result)
            except Exception as e:
                return f"Error: {str(e)}"
        
        return Tool(
            name="python_executor",
            func=safe_execute_python,
            description="Execute Python code to analyze the dataframe 'df'. Use pandas operations."
        )
    
    def _create_data_tool(self) -> Tool:
        """Create a tool for data operations."""
        def data_operation(operation: str) -> str:
            """Perform common data operations."""
            if self.df is None:
                return "No data loaded. Please load a dataset first."
            
            operation = operation.lower()
            
            if 'summary' in operation or 'describe' in operation:
                return self.df.describe().to_string()
            elif 'columns' in operation or 'schema' in operation:
                return f"Columns: {list(self.df.columns)}\nData types:\n{self.df.dtypes}"
            elif 'shape' in operation or 'size' in operation:
                return f"DataFrame shape: {self.df.shape[0]} rows, {self.df.shape[1]} columns"
            elif 'missing' in operation or 'null' in operation:
                return self.df.isnull().sum().to_string()
            else:
                return "Unknown operation. Try: summary, columns, shape, missing"
        
        return Tool(
            name="data_operations",
            func=data_operation,
            description="Perform data operations: summary, columns, shape, missing values"
        )
    
    def answer_question(self, question: str, return_visualization: bool = False) -> Dict[str, Any]:
        """
        Answer a natural-language question about the data.
        
        Args:
            question: Natural language question
            return_visualization: Whether to generate a visualization
            
        Returns:
            Dictionary with answer, reasoning, and optional visualization
        """
        if self.df is None:
            return {
                'answer': "No data loaded. Please upload a dataset first.",
                'reasoning': [],
                'visualization': None,
                'error': 'No data'
            }
        
        result = {
            'answer': '',
            'reasoning': [],
            'visualization': None,
            'code_executed': []
        }
        
        # If LLM is available, use it for complex queries
        if self.llm:
            try:
                # Generate Python code to answer the question
                prompt = f"""You are a data analyst. Given a DataFrame 'df', write Python code to answer this question:

Question: {question}

Available columns: {list(self.df.columns)}
DataFrame shape: {self.df.shape}

Write only the Python code (one expression or statement) that will answer this question. 
The code should use pandas operations on the DataFrame 'df'.
Return only the code, nothing else."""

                response = self.llm.invoke([HumanMessage(content=prompt)])
                code = response.content.strip()
                
                # Clean code (remove markdown code blocks if present)
                if code.startswith('```python'):
                    code = code[9:]
                if code.startswith('```'):
                    code = code[3:]
                if code.endswith('```'):
                    code = code[:-3]
                code = code.strip()
                
                result['code_executed'].append(code)
                
                # Execute code
                safe_dict = {
                    'pd': pd,
                    'np': np,
                    'df': self.df.copy(),
                }
                
                exec(f"answer_value = {code}", {"__builtins__": {}}, safe_dict)
                answer_value = safe_dict.get('answer_value')
                
                # Generate explanation
                explain_prompt = f"""Explain this data analysis result in natural language:

Question: {question}
Code executed: {code}
Result: {answer_value}

Provide a clear, concise explanation of the result."""
                
                explanation = self.llm.invoke([HumanMessage(content=explain_prompt)])
                result['answer'] = explanation.content
                result['reasoning'] = [f"Executed: {code}", f"Result: {str(answer_value)[:200]}"]
                
            except Exception as e:
                logger.error(f"Error in LLM-based answer: {e}")
                result['error'] = str(e)
                # Fall back to rule-based
                result.update(self._rule_based_answer(question))
        else:
            # Use rule-based approach
            result.update(self._rule_based_answer(question))
        
        # Generate visualization if requested
        if return_visualization:
            try:
                vis = self._generate_visualization(question)
                result['visualization'] = vis
            except Exception as e:
                logger.warning(f"Could not generate visualization: {e}")
        
        return result
    
    def _rule_based_answer(self, question: str) -> Dict[str, Any]:
        """Rule-based fallback for answering questions."""
        question_lower = question.lower()
        
        # Detect question type
        if any(word in question_lower for word in ['top', 'highest', 'most', 'largest']):
            # Top N analysis
            if 'cause' in question_lower:
                return self._answer_top_causes(question)
            elif 'location' in question_lower or 'country' in question_lower or 'region' in question_lower:
                return self._answer_top_locations(question)
        
        elif 'trend' in question_lower or 'over time' in question_lower or 'change' in question_lower:
            return self._answer_trends(question)
        
        elif 'compare' in question_lower or 'comparison' in question_lower:
            return self._answer_comparison(question)
        
        elif 'summary' in question_lower or 'describe' in question_lower:
            summary = get_data_summary(self.df)
            return {
                'answer': f"Dataset summary: {self.df.shape[0]} rows, {self.df.shape[1]} columns. " +
                         f"Year range: {summary.get('year_range', 'N/A')}. " +
                         f"Columns: {', '.join(self.df.columns)}",
                'reasoning': ['Used get_data_summary utility']
            }
        
        return {
            'answer': "I can answer questions about trends, top causes/locations, comparisons, and dataset summaries. " +
                     "Please rephrase your question or use the visualization tools for more complex queries.",
            'reasoning': ['Rule-based answer']
        }
    
    def _answer_top_causes(self, question: str) -> Dict[str, Any]:
        """Answer questions about top causes."""
        if 'cause' not in self.df.columns and 'cause_name' not in self.df.columns:
            return {'answer': "No cause column found in dataset.", 'reasoning': []}
        
        cause_col = 'cause' if 'cause' in self.df.columns else 'cause_name'
        n = 5
        
        # Extract number if mentioned
        import re
        numbers = re.findall(r'\d+', question)
        if numbers:
            n = int(numbers[0])
        
        top = self.df.groupby(cause_col)['value'].sum().nlargest(n)
        
        return {
            'answer': f"Top {n} causes by total value:\n{top.to_string()}",
            'reasoning': [f'Grouped by {cause_col}, summed values, took top {n}']
        }
    
    def _answer_top_locations(self, question: str) -> Dict[str, Any]:
        """Answer questions about top locations."""
        location_col = None
        for col in ['location', 'location_name', 'country', 'region']:
            if col in self.df.columns:
                location_col = col
                break
        
        if not location_col:
            return {'answer': "No location column found.", 'reasoning': []}
        
        n = 5
        import re
        numbers = re.findall(r'\d+', question)
        if numbers:
            n = int(numbers[0])
        
        top = self.df.groupby(location_col)['value'].sum().nlargest(n)
        
        return {
            'answer': f"Top {n} locations by total value:\n{top.to_string()}",
            'reasoning': [f'Grouped by {location_col}, summed values, took top {n}']
        }
    
    def _answer_trends(self, question: str) -> Dict[str, Any]:
        """Answer questions about trends."""
        if 'year' not in self.df.columns:
            return {'answer': "No year column found for trend analysis.", 'reasoning': []}
        
        trend = self.df.groupby('year')['value'].sum()
        total_change = trend.iloc[-1] - trend.iloc[0]
        pct_change = (total_change / trend.iloc[0]) * 100
        
        return {
            'answer': f"Trend analysis: Total value changed from {trend.iloc[0]:.2f} to {trend.iloc[-1]:.2f} " +
                     f"({total_change:+.2f}, {pct_change:+.1f}%). Year range: {trend.index.min()} to {trend.index.max()}.",
            'reasoning': ['Aggregated by year, calculated change']
        }
    
    def _answer_comparison(self, question: str) -> Dict[str, Any]:
        """Answer comparison questions."""
        # Try to extract entities to compare
        import re
        # Simple pattern matching
        locations = []
        for col in ['location', 'location_name', 'country']:
            if col in self.df.columns:
                locations = self.df[col].unique().tolist()[:10]
                break
        
        # Find mentioned locations
        mentioned = [loc for loc in locations if loc.lower() in question.lower()]
        
        if len(mentioned) >= 2:
            comparison = self.df[self.df[col].isin(mentioned)].groupby(col)['value'].sum()
            return {
                'answer': f"Comparison:\n{comparison.to_string()}",
                'reasoning': [f'Compared {len(mentioned)} locations']
            }
        
        return {
            'answer': "Please specify which locations/causes you'd like to compare.",
            'reasoning': []
        }
    
    def _generate_visualization(self, question: str):
        """Generate a visualization based on the question."""
        question_lower = question.lower()
        
        try:
            if 'top' in question_lower and 'cause' in question_lower:
                n = 10
                import re
                numbers = re.findall(r'\d+', question_lower)
                if numbers:
                    n = int(numbers[0])
                return self.viz_agent.plot_top_causes(self.df, n=n)
            
            elif 'trend' in question_lower:
                return self.viz_agent.plot_trends(self.df)
            
            elif 'region' in question_lower or 'comparison' in question_lower:
                return self.viz_agent.plot_regional_comparison(self.df)
            
            else:
                # Default: trend plot
                return self.viz_agent.plot_trends(self.df)
        except Exception as e:
            logger.error(f"Visualization error: {e}")
            return None

