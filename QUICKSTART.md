# ChatGBD Quick Start Guide

## 🚀 5-Minute Setup

### Step 1: Install Dependencies

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

Or use the setup script:
```bash
bash setup.sh
```

### Step 2: Generate Example Data (if needed)

```bash
cd data
python generate_example_data.py
cd ..
```

### Step 3: Run the Application

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## 📋 Basic Workflow

1. **Load Data**
   - Click "📥 Load Example Dataset" in the sidebar, OR
   - Upload your own CSV/Excel file

2. **Clean Data**
   - Click "🧹 Clean & Harmonize Data"
   - Review the cleaning log

3. **Ask Questions**
   - Go to "💬 Chat Interface" tab
   - Type questions like:
     - "What are the top 5 causes of death?"
     - "Show me trends from 1990 to 2019"
     - "Compare Iran and Syria"

4. **Visualize**
   - Use "📈 Visualizations" tab for quick charts
   - Or ask for visualizations in the chat

## 🔑 Optional: OpenAI API Key

For LLM-powered features, add your API key in the sidebar. Without it, the system uses rule-based methods.

## 🐛 Troubleshooting

**Import errors?**
- Make sure you're in the project root directory
- Activate the virtual environment
- Check that all dependencies are installed

**No data showing?**
- Generate example data: `cd data && python generate_example_data.py`
- Or upload your own CSV file

**Agent not responding?**
- Check if OpenAI API key is set (if using LLM features)
- Review the error messages in the Streamlit interface
- Try simpler questions first

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore the API endpoints in `main.py`
- Customize agents in the `agents/` directory

