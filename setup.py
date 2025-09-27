#!/usr/bin/env python3
"""
Setup script for PDF OCR Batch Processor
Handles installation and initial configuration.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_tesseract():
    """Check if Tesseract is installed."""
    try:
        result = subprocess.run(['tesseract', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✅ Tesseract found: {version_line}")
            return True
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    
    print("❌ Tesseract not found")
    print_installation_instructions()
    return False

def print_installation_instructions():
    """Print Tesseract installation instructions based on OS."""
    system = platform.system().lower()
    
    print("\n📋 Tesseract Installation Instructions:")
    
    if system == "darwin":  # macOS
        print("   macOS:")
        print("   brew install tesseract")
        print("   brew install tesseract-lang  # for additional languages")
    
    elif system == "linux":
        print("   Ubuntu/Debian:")
        print("   sudo apt-get update")
        print("   sudo apt-get install tesseract-ocr")
        print("   sudo apt-get install tesseract-ocr-fra tesseract-ocr-deu  # additional languages")
    
    elif system == "windows":
        print("   Windows:")
        print("   1. Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("   2. Install the executable")
        print("   3. Add to PATH environment variable")
    
    else:
        print("   Please install Tesseract OCR for your operating system")
        print("   Visit: https://tesseract-ocr.github.io/tessdoc/Installation.html")

def install_requirements():
    """Install Python requirements."""
    print("\n📦 Installing Python dependencies...")
    
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True)
        print("✅ Python dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def create_directories():
    """Create necessary directories."""
    directories = ['input_pdfs', 'output_pdfs', 'logs']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def create_sample_files():
    """Create sample configuration files."""
    # Create .gitignore if it doesn't exist
    gitignore_path = Path('.gitignore')
    if not gitignore_path.exists():
        gitignore_content = """# PDF files
*.pdf

# Logs
logs/
*.log

# Environment files
.env
config.env

# Python
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.venv/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
"""
        gitignore_path.write_text(gitignore_content)
        print("✅ Created .gitignore")

def test_installation():
    """Test the installation by running a basic check."""
    print("\n🧪 Testing installation...")
    
    try:
        from batch_processor import BatchProcessor
        from ocr_processor import OCRProcessor
        from pdf_scanner import PDFScanner
        
        print("✅ All modules imported successfully")
        
        # Test basic initialization
        config = {
            'input_dir': 'input_pdfs',
            'output_dir': 'output_pdfs'
        }
        processor = BatchProcessor(config)
        print("✅ BatchProcessor initialized successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Initialization error: {e}")
        return False

def main():
    """Main setup function."""
    print("🚀 PDF OCR Batch Processor Setup")
    print("=" * 40)
    
    # Check prerequisites
    if not check_python_version():
        sys.exit(1)
    
    if not check_tesseract():
        print("\n⚠️  Tesseract installation required before proceeding")
        response = input("Continue with Python setup anyway? (y/N): ")
        if response.lower() != 'y':
            sys.exit(1)
    
    # Install Python dependencies
    if not install_requirements():
        sys.exit(1)
    
    # Create directories
    print("\n📁 Creating directories...")
    create_directories()
    
    # Create sample files
    print("\n📄 Creating configuration files...")
    create_sample_files()
    
    # Test installation
    if test_installation():
        print("\n🎉 Setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Place your PDF files in the 'input_pdfs' folder")
        print("2. Run: python main.py")
        print("3. Check the 'output_pdfs' folder for processed files")
        print("\n📖 For more information, see README.md")
    else:
        print("\n❌ Setup completed with errors")
        print("Please check the error messages above and try again")

if __name__ == "__main__":
    main()
