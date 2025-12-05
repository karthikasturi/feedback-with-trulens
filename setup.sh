#!/bin/bash

# Setup script for TruLens LLM Observability Lab
# This script helps you get started quickly

set -e  # Exit on error

echo "=============================================="
echo "  TruLens LLM Observability Lab - Setup"
echo "=============================================="
echo ""

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Found: Python $python_version"

# Check if Python 3.8+
major=$(echo $python_version | cut -d. -f1)
minor=$(echo $python_version | cut -d. -f2)

if [ "$major" -lt 3 ] || ([ "$major" -eq 3 ] && [ "$minor" -lt 8 ]); then
    echo "   ❌ Python 3.8+ required. Found: $python_version"
    exit 1
fi
echo "   ✓ Python version OK"
echo ""

# Create virtual environment (optional)
read -p "📦 Create virtual environment? (recommended) [y/N]: " create_venv
if [[ $create_venv =~ ^[Yy]$ ]]; then
    echo "   Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    echo "   ✓ Virtual environment created and activated"
    echo "   (To activate later: source venv/bin/activate)"
else
    echo "   Skipping virtual environment"
fi
echo ""

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt
echo "   ✓ Dependencies installed"
echo ""

# Setup .env file
if [ ! -f .env ]; then
    echo "⚙️  Setting up environment variables..."
    read -p "   Do you have an OpenAI API key? [y/N]: " has_key
    
    if [[ $has_key =~ ^[Yy]$ ]]; then
        read -p "   Enter your OpenAI API key: " api_key
        echo "OPENAI_API_KEY=$api_key" > .env
        echo "   ✓ .env file created with your API key"
    else
        cp .env.example .env
        echo "   ✓ .env file created (using mock responses)"
        echo "   📝 You can add your API key to .env later"
    fi
else
    echo "⚙️  .env file already exists"
    echo "   ✓ Using existing configuration"
fi
echo ""

# Verify installation
echo "🔍 Verifying installation..."
python3 -c "import trulens_eval; import openai; import dotenv; print('   ✓ All packages imported successfully')"
echo ""

# Success
echo "=============================================="
echo "  ✅ Setup Complete!"
echo "=============================================="
echo ""
echo "🚀 Next Steps:"
echo ""
echo "1. Navigate to the trulens directory:"
echo "   cd trulens"
echo ""
echo "2. Run Stage 1:"
echo "   python stage1_basic_call_and_capture.py"
echo ""
echo "3. Follow the stages in order (1-5)"
echo ""
echo "4. Read the documentation:"
echo "   - README.md (this directory) - Overview"
echo "   - trulens/README.md - Detailed stage guide"
echo ""
echo "📚 For help, see: README.md"
echo ""
echo "Happy learning! 🎉"
