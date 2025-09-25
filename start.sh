#!/bin/bash

echo "🚀 Starting Data Analysis Learning Platform..."
echo ""

# Activate virtual environment and run Streamlit
cd "$(dirname "$0")"
source .venv/bin/activate
streamlit run app.py