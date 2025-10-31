#!/bin/bash
# Quick setup script for cloud environments (Replit, Codespaces, etc.)

echo "🚀 Setting up ChatGBD for cloud environment..."

# Detect environment
if [ -n "$REPL_SLUG" ]; then
    echo "📦 Detected Replit environment"
    PLATFORM="replit"
elif [ -n "$CODESPACE_NAME" ]; then
    echo "📦 Detected GitHub Codespaces"
    PLATFORM="codespaces"
else
    echo "📦 Generic cloud environment"
    PLATFORM="generic"
fi

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Generate example data if needed
if [ ! -f "data/example_gbd.csv" ]; then
    echo "📊 Generating example dataset..."
    cd data
    python generate_example_data.py
    cd ..
fi

# Create .streamlit directory if it doesn't exist
mkdir -p .streamlit

echo "✅ Setup complete!"
echo ""
echo "To run the application:"
echo "  streamlit run app.py"
echo ""
echo "The app will be available at the URL shown by your cloud platform."

