#!/bin/bash

echo "=========================================="
echo "Student Placement Predictor - Setup Script"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "Error: Python 3 is not installed!"
    exit 1
fi

echo ""
echo "Installing required packages..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies!"
    exit 1
fi

echo ""
echo "Creating models directory..."
mkdir -p models

echo ""
echo "Training ML models..."
python3 model_training.py

if [ $? -ne 0 ]; then
    echo "Warning: Model training encountered issues."
    echo "You can train models manually by running: python3 model_training.py"
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "To run the application, use:"
echo "  streamlit run app.py"
echo ""
