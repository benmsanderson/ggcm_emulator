#!/bin/bash

# GGCM Emulator - Virtual Environment Setup Script
# Creates a Python virtual environment and installs project dependencies

# Exit on error
set -e

# Define environment name
VENV_NAME="ggcm_env"

# Check if venv already exists
if [ -d "$VENV_NAME" ]; then
    echo "Virtual environment '$VENV_NAME' already exists."
    read -p "Do you want to recreate it? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf "$VENV_NAME"
        echo "Removed existing virtual environment."
    else
        echo "Using existing environment. Activating..."
        source "$VENV_NAME/bin/activate"
        exit 0
    fi
fi

# Create virtual environment
echo "Creating virtual environment '$VENV_NAME'..."
python3 -m venv "$VENV_NAME"

# Activate virtual environment
echo "Activating virtual environment..."
source "$VENV_NAME/bin/activate"

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing project dependencies..."
pip install -r requirements.txt

echo ""
echo "✓ Virtual environment setup complete!"
echo ""
echo "To activate the environment, run:"
echo "  source $VENV_NAME/bin/activate"
echo ""
echo "To deactivate, run:"
echo "  deactivate"
