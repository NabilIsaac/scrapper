#!/bin/bash

# PDF OCR Batch Processor - Quick Start Script

echo "🚀 PDF OCR Batch Processor - Quick Start"
echo "========================================"

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is required but not installed"
    exit 1
fi

echo "✅ pip3 found"

# Install dependencies
echo ""
echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Create directories
echo ""
echo "📁 Creating directories..."
mkdir -p input_pdfs output_pdfs logs

echo "✅ Directories created"

# Run system test
echo ""
echo "🧪 Running system test..."
python3 test_system.py

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 Quick start completed successfully!"
    echo ""
    echo "📋 Next steps:"
    echo "1. Add PDF files to the 'input_pdfs' directory"
    echo "2. Run: python3 main.py"
    echo "3. Check results in 'output_pdfs' directory"
    echo ""
    echo "📖 For more information, see README.md"
else
    echo ""
    echo "⚠️  Quick start completed with warnings"
    echo "   Check the test output above for details"
fi
