#!/bin/bash

# Salon Booking System - Backend Dependency Installation Script
# This script installs all required Python dependencies

echo "🚀 Installing Salon Booking System Backend Dependencies..."
echo "=================================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed!"
    echo "Please install Python 3.9 or higher and try again."
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.9"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python 3.9 or higher is required!"
    echo "Current version: $python_version"
    exit 1
fi

echo "✅ Python $python_version detected"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed!"
    echo "Please install pip and try again."
    exit 1
fi

echo "✅ pip3 detected"

# Upgrade pip
echo "🔄 Upgrading pip..."
python3 -m pip install --upgrade pip

# Install dependencies
echo "🔄 Installing dependencies from requirements.txt..."
python3 -m pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully!"
else
    echo "❌ Failed to install dependencies!"
    echo "Please check the error messages above and try again."
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    if [ -f env.example ]; then
        echo "🔄 Creating .env file from example..."
        cp env.example .env
        echo "✅ .env file created!"
        echo "⚠️  Please update the .env file with your actual configuration values."
    else
        echo "⚠️  No env.example file found. You may need to create .env manually."
    fi
else
    echo "✅ .env file already exists!"
fi

echo ""
echo "🎉 Backend setup completed!"
echo ""
echo "Next steps:"
echo "1. Update the .env file with your database configuration"
echo "2. Set up your database (PostgreSQL or SQLite)"
echo "3. Run: python3 app.py"
echo ""
echo "For more information, see the README.md file."
