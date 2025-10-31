"""
ChatGBD - Streamlit Application
Main interface for the AI Agent platform for GBD-style data analysis.
"""

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import logging
import sys
import os

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

from agents.data_agent import DataCleaningAgent
from agents.viz_agent import VisualizationAgent
from agents.insight_agent import InsightAgent
from utils.io_utils import load_data, validate_schema, harmonize_data, get_data_summary
from utils.cleaning_utils import detect_missing_values, standardize_columns

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="ChatGBD - AI Agent for GBD Data Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'df' not in st.session_state:
    st.session_state.df = None
if 'cleaned_df' not in st.session_state:
    st.session_state.cleaned_df = None
if 'insight_agent' not in st.session_state:
    st.session_state.insight_agent = None
if 'viz_agent' not in st.session_state:
    st.session_state.viz_agent = VisualizationAgent()
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'cleaning_log' not in st.session_state:
    st.session_state.cleaning_log = None


def main():
    """Main application function."""
    st.title("📊 ChatGBD")
    st.markdown("### AI Agent Platform for Global Burden of Disease Data Analysis")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Key input (optional)
        api_key = st.text_input(
            "OpenAI API Key (optional)",
            type="password",
            help="Leave empty to use rule-based methods. Get free credits at platform.openai.com"
        )
        
        if api_key:
            os.environ['OPENAI_API_KEY'] = api_key
        
        # Cloud environment notice
        if os.environ.get('REPLIT_DB_URL') or os.environ.get('CODESPACE_NAME'):
            st.info("🌐 Running in cloud environment")
        
        st.markdown("---")
        st.header("📁 Data Management")
        
        # Load example data
        if st.button("📥 Load Example Dataset"):
            example_path = Path(__file__).parent / "data" / "example_gbd.csv"
            if example_path.exists():
                try:
                    df = load_data(str(example_path))
                    st.session_state.df = df
                    st.session_state.cleaned_df = None
                    st.session_state.insight_agent = None
                    st.success(f"Loaded example dataset: {len(df)} rows")
                except Exception as e:
                    st.error(f"Error loading example: {e}")
            else:
                st.error("Example dataset not found. Please generate it first.")
        
        # File upload
        uploaded_file = st.file_uploader(
            "Upload CSV or Excel file",
            type=['csv', 'xlsx', 'xls']
        )
        
        if uploaded_file:
            try:
                file_type = uploaded_file.name.split('.')[-1]
                # Save temporarily
                if os.name == 'nt':  # Windows
                    temp_path = os.path.join(os.environ.get('TEMP', '.'), uploaded_file.name)
                else:  # Unix/Linux
                    temp_path = f"/tmp/{uploaded_file.name}"
                
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                df = load_data(temp_path, file_type=file_type)
                st.session_state.df = df
                st.session_state.cleaned_df = None
                st.session_state.insight_agent = None
                st.success(f"Loaded {len(df)} rows from {uploaded_file.name}")
                
                # Clean up
                if os.path.exists(temp_path):
                    os.remove(temp_path)
            except Exception as e:
                st.error(f"Error loading file: {e}")
        
        # Display current data info
        if st.session_state.df is not None:
            st.markdown("---")
            st.markdown(f"**Current Dataset:** {st.session_state.df.shape[0]} rows × {st.session_state.df.shape[1]} columns")
            
            if st.button("🧹 Clean & Harmonize Data"):
                with st.spinner("Cleaning data..."):
                    try:
                        cleaning_agent = DataCleaningAgent(api_key=api_key if api_key else None)
                        cleaned_df, log = cleaning_agent.clean_dataframe(st.session_state.df, auto_clean=True)
                        st.session_state.cleaned_df = cleaned_df
                        st.session_state.cleaning_log = log
                        st.session_state.insight_agent = InsightAgent(
                            df=cleaned_df,
                            api_key=api_key if api_key else None
                        )
                        st.success("Data cleaned successfully!")
                        st.json(log)
                    except Exception as e:
                        st.error(f"Error cleaning data: {e}")
    
    # Main content area
    if st.session_state.df is None:
        st.info("👈 Please load a dataset using the sidebar to get started.")
        st.markdown("""
        ### Getting Started
        
        1. **Load Data**: Use the sidebar to load an example dataset or upload your own CSV/Excel file
        2. **Clean Data**: Click "Clean & Harmonize Data" to automatically process your dataset
        3. **Ask Questions**: Use the chat interface to ask questions about your data
        4. **Visualize**: Generate interactive visualizations based on your queries
        
        ### Example Questions
        
        - "What are the top 5 causes of death in 2019?"
        - "Show me the trend of cardiovascular DALYs from 1990 to 2020"
        - "Compare cardiovascular disease DALYs between Iran and Syria"
        - "What's the summary of the dataset?"
        
        ### 💡 Running in Cloud?
        
        This app works perfectly in free cloud environments like Replit, Streamlit Cloud, or GitHub Codespaces.
        See `FREE_CLOUD_SETUP.md` for setup instructions.
        """)
    else:
        # Tabs for different views
        tab1, tab2, tab3, tab4 = st.tabs([
            "💬 Chat Interface", 
            "📊 Data Explorer",
            "📈 Visualizations",
            "📋 Data Summary"
        ])
        
        # Use cleaned data if available, otherwise raw
        active_df = st.session_state.cleaned_df if st.session_state.cleaned_df is not None else st.session_state.df
        
        with tab1:
            st.header("Conversational Data Analysis")
            
            if st.session_state.insight_agent is None:
                # Initialize agent
                st.session_state.insight_agent = InsightAgent(
                    df=active_df,
                    api_key=api_key if api_key else None
                )
            
            # Chat interface
            for i, (role, message, viz) in enumerate(st.session_state.chat_history):
                with st.chat_message(role):
                    st.write(message)
                    if viz:
                        st.plotly_chart(viz, use_container_width=True)
            
            # Question input
            question = st.chat_input("Ask a question about your data...")
            
            if question:
                # Add user message
                st.session_state.chat_history.append(("user", question, None))
                with st.chat_message("user"):
                    st.write(question)
                
                # Get answer
                with st.chat_message("assistant"):
                    with st.spinner("Analyzing..."):
                        try:
                            result = st.session_state.insight_agent.answer_question(
                                question,
                                return_visualization=True
                            )
                            
                            st.write(result['answer'])
                            
                            if result.get('visualization'):
                                st.plotly_chart(result['visualization'], use_container_width=True)
                                st.session_state.chat_history.append(
                                    ("assistant", result['answer'], result.get('visualization'))
                                )
                            else:
                                st.session_state.chat_history.append(
                                    ("assistant", result['answer'], None)
                                )
                            
                            if result.get('reasoning'):
                                with st.expander("View reasoning"):
                                    for r in result['reasoning']:
                                        st.text(r)
                            
                        except Exception as e:
                            error_msg = f"Error: {str(e)}"
                            st.error(error_msg)
                            st.session_state.chat_history.append(("assistant", error_msg, None))
        
        with tab2:
            st.header("Data Explorer")
            st.dataframe(active_df, use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Data Info")
                st.write(f"**Shape:** {active_df.shape[0]} rows × {active_df.shape[1]} columns")
                st.write(f"**Memory:** {active_df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
            
            with col2:
                st.subheader("Column Types")
                st.dataframe(active_df.dtypes.reset_index().rename(columns={0: 'Type'}))
        
        with tab3:
            st.header("Create Visualizations")
            
            viz_agent = st.session_state.viz_agent
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Quick Visualizations")
                
                if st.button("📈 Show Trends Over Time"):
                    try:
                        group_by = st.selectbox(
                            "Group by",
                            [None] + [col for col in active_df.columns if col not in ['year', 'value']],
                            key="trend_group"
                        )
                        fig = viz_agent.plot_trends(active_df, group_by=group_by)
                        st.plotly_chart(fig, use_container_width=True)
                    except Exception as e:
                        st.error(f"Error: {e}")
                
                if st.button("🏆 Top Causes"):
                    try:
                        n = st.number_input("Number of causes", min_value=5, max_value=20, value=10, key="top_n")
                        year = st.selectbox("Year (optional)", [None] + sorted(active_df['year'].unique().tolist()), key="top_year")
                        fig = viz_agent.plot_top_causes(active_df, n=int(n), year=year)
                        st.plotly_chart(fig, use_container_width=True)
                    except Exception as e:
                        st.error(f"Error: {e}")
            
            with col2:
                st.subheader("Regional Comparisons")
                
                if st.button("🌍 Regional Comparison"):
                    try:
                        year = st.selectbox("Year", sorted(active_df['year'].unique().tolist()), key="region_year")
                        fig = viz_agent.plot_regional_comparison(active_df, year=int(year))
                        st.plotly_chart(fig, use_container_width=True)
                    except Exception as e:
                        st.error(f"Error: {e}")
        
        with tab4:
            st.header("Data Summary")
            
            summary = get_data_summary(active_df)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Basic Statistics")
                st.json({
                    'Shape': summary['shape'],
                    'Columns': summary['columns'],
                    'Year Range': summary.get('year_range', 'N/A'),
                    'Memory Usage (MB)': round(summary['memory_usage_mb'], 2)
                })
            
            with col2:
                st.subheader("Missing Values")
                missing_df = pd.DataFrame({
                    'Column': list(summary['missing_values'].keys()),
                    'Missing Count': list(summary['missing_values'].values())
                })
                st.dataframe(missing_df[missing_df['Missing Count'] > 0])
            
            if st.session_state.cleaning_log:
                st.subheader("Cleaning Log")
                st.json(st.session_state.cleaning_log)


if __name__ == "__main__":
    main()
