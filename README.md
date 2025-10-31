# ChatGBD: AI Agent Platform for Global Burden of Disease Data Analysis

<div align="center">

**An intelligent, agentic system for analyzing and visualizing GBD-style epidemiological data through natural language interaction**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28-red.svg)](https://streamlit.io/)
[![LangChain](https://img.shields.io/badge/LangChain-0.1-orange.svg)](https://www.langchain.com/)

</div>

---

## 🎯 Overview

**ChatGBD** is an open-source AI Agent platform designed to help researchers, epidemiologists, and public health professionals interact with, analyze, and visualize Global Burden of Disease (GBD)-style data through natural language queries. The system combines the power of large language models (LLMs) with specialized data analysis tools to provide an intuitive, conversational interface for complex epidemiological data.

### Key Features

- 🤖 **Autonomous Agents**: Multi-agent architecture for data cleaning, exploration, visualization, and insights
- 💬 **Natural Language Interface**: Ask questions in plain English ("What's the trend of cardiovascular DALYs in MENA from 1990–2020?")
- 📊 **Automated EDA**: Automatic exploratory data analysis with intelligent recommendations
- 🧹 **Data Harmonization**: Automatic detection and correction of data inconsistencies
- 📈 **Interactive Visualizations**: Publication-quality charts and plots (trends, choropleths, treemaps)
- 🔄 **Agentic Autonomy**: Agents reason, plan, and execute code to answer complex queries
- 📚 **Extensible Architecture**: Modular design for easy extension and customization

---

## 🏗️ Architecture

### Tech Stack

- **Backend**: Python 3.11+, FastAPI
- **Frontend**: Streamlit
- **LLM Framework**: LangChain
- **Data Processing**: pandas, numpy
- **Visualization**: Plotly, Seaborn, Altair
- **Caching**: SQLite (optional, can be extended)

### Core Modules

1. **Data Ingestion Module** (`utils/io_utils.py`)
   - Upload CSV/Excel files
   - Schema validation and harmonization
   - Automatic format conversion

2. **Data Cleaning Agent** (`agents/data_agent.py`)
   - Autonomous missing value detection
   - Imputation strategies
   - Anomaly detection
   - Standardization and normalization

3. **Exploration Agent** (integrated in `insight_agent.py`)
   - Automatic EDA reports
   - Top causes/trends analysis
   - Regional comparisons

4. **Insight Agent** (`agents/insight_agent.py`)
   - Natural language question answering
   - Chain-of-thought reasoning
   - Code generation and execution
   - Context-aware responses

5. **Visualization Agent** (`agents/viz_agent.py`)
   - Interactive Plotly charts
   - Trend analysis
   - Regional comparisons
   - Choropleth maps
   - Treemaps and hierarchical visualizations

6. **Knowledge Agent** (future: embeddings for GBD metadata)

---

## 🌐 Website

A professional showcase website is available in the `website/` directory. Simply open `website/index.html` in your browser to view it.

## ☁️ Running in Free Cloud Environments

**Don't have local hardware?** No problem! ChatGBD works perfectly in free cloud environments. **You don't need a GPU** - it runs great on CPU.

See **[FREE_CLOUD_SETUP.md](FREE_CLOUD_SETUP.md)** for detailed instructions on:
- 🟢 **Streamlit Cloud** - Free hosting (recommended for deployment)
- 🟢 **Replit** - Free development environment (recommended for testing)
- 🟢 **GitHub Codespaces** - Free VS Code in browser
- 🟢 **HuggingFace Spaces** - Free AI/ML hosting
- 🟢 And more options!

**Quick Start on Replit:**
1. Go to [replit.com](https://replit.com) and create account
2. Create new Python Repl
3. Upload this project
4. Run: `pip install -r requirements.txt && streamlit run app.py`
5. Your app will be live!

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- pip or conda package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ChatGBD
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables** (optional, for LLM features)
   ```bash
   # Create a .env file
   echo "OPENAI_API_KEY=your_api_key_here" > .env
   ```
   
   Note: The system works without an API key using rule-based methods, but LLM features require an OpenAI API key.

5. **Generate example dataset** (optional)
   ```bash
   cd data
   python generate_example_data.py
   cd ..
   ```

### Running the Application

#### Option 1: Streamlit UI (Recommended for Prototype)

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

#### Option 2: FastAPI Backend

```bash
python main.py
# Or
uvicorn main:app --reload
```

API documentation available at `http://localhost:8000/docs`

---

## 💡 Usage Examples

### 1. Loading Data

**Via Streamlit UI:**
- Click "📥 Load Example Dataset" in the sidebar, or
- Upload your own CSV/Excel file using the file uploader

**Via API:**
```bash
curl -X POST "http://localhost:8000/api/upload" \
  -F "file=@your_data.csv"
```

### 2. Cleaning Data

The Data Cleaning Agent automatically:
- Validates schema
- Harmonizes column names and formats
- Detects missing values and anomalies
- Standardizes categorical variables
- Imputes missing values (if configured)

**In Streamlit:** Click "🧹 Clean & Harmonize Data" button

### 3. Asking Questions

**Example Questions:**
- "What are the top 5 causes of death in 2019?"
- "Show me the trend of cardiovascular DALYs from 1990 to 2020"
- "Compare cardiovascular disease DALYs between Iran and Syria from 2000-2020"
- "What's the summary of the dataset?"
- "What are the top 10 causes in Eastern Mediterranean Region in 2019?"

The Insight Agent will:
1. Interpret your question
2. Generate and execute Python code
3. Return textual and visual answers
4. Explain the reasoning behind the analysis

### 4. Generating Visualizations

The Visualization Agent can create:
- **Trend plots**: Time series of metrics
- **Top causes charts**: Horizontal bar charts of leading causes
- **Regional comparisons**: Bar charts comparing regions/countries
- **Choropleth maps**: Geographic distribution (requires location codes)
- **Treemaps**: Hierarchical breakdowns

---

## 📁 Project Structure

```
ChatGBD/
├── agents/                 # AI Agent modules
│   ├── __init__.py
│   ├── data_agent.py      # Data cleaning agent
│   ├── viz_agent.py       # Visualization agent
│   └── insight_agent.py   # Natural language QA agent
├── data/                   # Data storage
│   ├── example_gbd.csv    # Example dataset (generate first)
│   └── generate_example_data.py
├── utils/                  # Utility modules
│   ├── __init__.py
│   ├── io_utils.py        # Data I/O and validation
│   └── cleaning_utils.py  # Data cleaning utilities
├── app.py                 # Streamlit frontend
├── main.py                # FastAPI backend
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── .env                  # Environment variables (create this)
```

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

### Agent Configuration

Agents can be customized in their respective classes:

- **Model Selection**: Change `model_name` parameter (e.g., "gpt-4", "gpt-3.5-turbo")
- **Temperature**: Adjust creativity/randomness (0.0-1.0)
- **Visualization Style**: Choose between Plotly, Seaborn, or Matplotlib

---

## 🧪 Example Workflow

1. **User uploads CSV** → Data Ingestion Module loads and validates
2. **User clicks "Clean Data"** → Data Cleaning Agent autonomously:
   - Detects missing values: "15% missing in 'value' column"
   - Standardizes locations: "Standardized 7 location names"
   - Imputes values: "Forward-filled 1,234 missing values"
   - Reports anomalies: "Detected 12 statistical outliers"
3. **User asks**: "What's the trend of cardiovascular DALYs in MENA from 1990–2020?"
   - Insight Agent interprets query
   - Executes: `df[(df['cause']=='Cardiovascular') & (df['measure']=='DALYs')].groupby('year')['value'].sum()`
   - Visualization Agent creates trend plot
   - Returns: "Cardiovascular DALYs increased from X in 1990 to Y in 2020 (+Z%)"
4. **User requests visualization** → Interactive Plotly chart displayed

---

## 🚧 Future Enhancements (TODOs)

- [ ] Integration with WHO or IHME GBD API
- [ ] Time-series forecasting (ARIMA, Prophet)
- [ ] Vector embeddings for GBD metadata retrieval
- [ ] Multi-agent collaboration (Data Agent + Epidemiology Agent + Viz Agent)
- [ ] User session persistence (SQLite/database)
- [ ] Export capabilities (PDF reports, PowerPoint)
- [ ] Custom cause hierarchy management
- [ ] Uncertainty intervals visualization
- [ ] Batch processing for multiple datasets
- [ ] API authentication and rate limiting

---

## 🛠️ Development

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black .
```

### Adding New Agents

1. Create a new file in `agents/` directory
2. Implement agent class with standard interface
3. Register in `agents/__init__.py`
4. Add tools/prompts as needed

### Extending Data Schemas

Modify `GBD_SCHEMA` in `utils/io_utils.py` to support additional columns or formats.

---

## 📄 License

This project is open-source. Please check the LICENSE file for details.

---

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

---

## 📧 Contact

For questions, issues, or collaborations, please open an issue on GitHub.

---

## 🙏 Acknowledgments

- Inspired by the Global Burden of Disease (GBD) project at the Institute for Health Metrics and Evaluation (IHME)
- Built with LangChain, Streamlit, FastAPI, and the open-source Python data science ecosystem

---

**Made with ❤️ for the public health research community**

