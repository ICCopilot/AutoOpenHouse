#!/bin/bash

# Gmail Automation Suite - Quick Setup Script
# This script helps you set up the project quickly

set -e  # Exit on any error

echo "🏠 Gmail Automation Suite - Quick Setup"
echo "======================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.7 or higher."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: requirements.txt not found. Are you in the AutoOpenHouse directory?"
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📚 Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Set up Google Cloud Project and enable Gmail API:"
echo "   https://console.cloud.google.com/"
echo ""
echo "2. Download OAuth 2.0 credentials and save as 'credentials.json'"
echo "   (You can use credentials.json.example as a template)"
echo ""
echo "3. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "4. Run your first script:"
echo "   python gmail_auto_reply.py"
echo ""
echo "📖 For detailed instructions, see README.md"
echo ""
echo "Happy automating! 🚀"
