#!/bin/bash

# Closer AI Setup Script for macOS
# This script activates the virtual environment and runs the verification script

echo "========================================="
echo "Closer AI - macOS Setup Script"
echo "========================================="

# Check if we're in the correct directory
if [ ! -f "check.py" ]; then
    echo "Error: check.py not found!"
    echo "Please run this script from the closer-ai project root directory."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "closer_ai_env" ]; then
    echo "Creating virtual environment..."
    python3 -m venv closer_ai_env
    if [ $? -ne 0 ]; then
        echo "Error: Failed to create virtual environment"
        exit 1
    fi
    echo "Virtual environment created successfully!"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source closer_ai_env/bin/activate

# Check if activation was successful
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Error: Failed to activate virtual environment"
    exit 1
fi

echo "Virtual environment activated: $VIRTUAL_ENV"

# Install/upgrade pip
echo "Updating pip..."
pip install --upgrade pip

# Check if requirements.txt exists and install dependencies
if [ -f "requirements.txt" ]; then
    echo "Installing dependencies from requirements.txt..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "Error: Failed to install dependencies"
        exit 1
    fi
    echo "Dependencies installed successfully!"
else
    echo "Warning: requirements.txt not found"
fi

# Run the verification script
echo "Running verification checks..."
python check.py

# Check the result
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Setup verification completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Add your OpenAI API key to .env file"
    echo "2. Add Firebase credentials (serviceAccountKey.json)"
    echo "3. Run: python setup_firebase.py"
    echo "4. Start API: python api/main.py"
else
    echo ""
    echo "❌ Setup verification failed!"
    echo "Please check the errors above and fix them."
fi

echo ""
echo "To continue working with the project later, run:"
echo "source closer_ai_env/bin/activate"