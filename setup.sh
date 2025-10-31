#!/bin/bash
# Setup script for ChatGBD

echo "🚀 Setting up ChatGBD..."

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Generate example data if not exists
if [ ! -f "data/example_gbd.csv" ]; then
    echo "📊 Generating example dataset..."
    cd data
    python generate_example_data.py
    cd ..
fi

echo "✅ Setup complete!"
echo ""
echo "To run the application:"
echo "  streamlit run app.py"
echo ""
echo "Or for the API:"
echo "  python main.py"

