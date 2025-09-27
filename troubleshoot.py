#!/usr/bin/env python3
"""
Troubleshooting script for PDF OCR Batch Processor
Diagnoses common issues and provides solutions.
"""

import sys
import subprocess
import os
from pathlib import Path

def check_python_version():
    """Check Python version."""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version >= (3, 8):
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Need Python 3.8+")
        return False

def check_virtual_environment():
    """Check if virtual environment is activated."""
    print("\n🔧 Checking virtual environment...")
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Virtual environment is activated")
        return True
    else:
        print("❌ Virtual environment not activated")
        print("   Solution: source venv/bin/activate")
        return False

def check_dependencies():
    """Check if all dependencies are installed."""
    print("\n📦 Checking dependencies...")
    required_packages = [
        'PyPDF2', 'pdf2image', 'pytesseract', 'PIL', 'cv2', 'numpy', 'fitz', 'schedule'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            if package == 'PIL':
                import PIL
            elif package == 'cv2':
                import cv2
            elif package == 'fitz':
                import fitz
            else:
                __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n   Solution: pip install -r requirements.txt")
        return False
    return True

def check_tesseract():
    """Check if Tesseract is installed."""
    print("\n🔍 Checking Tesseract...")
    try:
        result = subprocess.run(['tesseract', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✅ {version_line}")
            return True
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    
    print("❌ Tesseract not found")
    print("   Solution:")
    print("   - macOS: brew install tesseract")
    print("   - Ubuntu: sudo apt-get install tesseract-ocr")
    print("   - Windows: Download from GitHub releases")
    return False

def check_poppler():
    """Check if Poppler is installed."""
    print("\n📄 Checking Poppler...")
    try:
        result = subprocess.run(['pdftoppm', '-h'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✅ Poppler is installed")
            return True
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    
    print("❌ Poppler not found")
    print("   Solution:")
    print("   - macOS: brew install poppler")
    print("   - Ubuntu: sudo apt-get install poppler-utils")
    return False

def check_directories():
    """Check if required directories exist."""
    print("\n📁 Checking directories...")
    directories = ['input_pdfs', 'output_pdfs', 'logs']
    
    all_exist = True
    for directory in directories:
        if Path(directory).exists():
            print(f"✅ {directory}/ exists")
        else:
            print(f"❌ {directory}/ missing")
            all_exist = False
    
    if not all_exist:
        print("   Solution: mkdir -p input_pdfs output_pdfs logs")
    
    return all_exist

def check_permissions():
    """Check write permissions."""
    print("\n🔐 Checking permissions...")
    directories = ['input_pdfs', 'output_pdfs', 'logs']
    
    all_writable = True
    for directory in directories:
        if Path(directory).exists():
            try:
                test_file = Path(directory) / "test_write.tmp"
                test_file.write_text("test")
                test_file.unlink()
                print(f"✅ {directory}/ writable")
            except Exception:
                print(f"❌ {directory}/ not writable")
                all_writable = False
    
    return all_writable

def check_pdf_files():
    """Check for PDF files in input directory."""
    print("\n📋 Checking PDF files...")
    input_dir = Path('input_pdfs')
    if not input_dir.exists():
        print("❌ input_pdfs directory doesn't exist")
        return False
    
    pdf_files = list(input_dir.glob('*.pdf'))
    if pdf_files:
        print(f"✅ Found {len(pdf_files)} PDF file(s)")
        for pdf in pdf_files:
            print(f"   - {pdf.name}")
        return True
    else:
        print("❌ No PDF files found in input_pdfs/")
        print("   Solution: Add PDF files to input_pdfs/ directory")
        return False

def run_quick_test():
    """Run a quick processing test."""
    print("\n🧪 Running quick test...")
    try:
        from batch_processor import BatchProcessor
        
        config = {
            'input_dir': 'input_pdfs',
            'output_dir': 'output_pdfs'
        }
        processor = BatchProcessor(config)
        
        # Get stats
        stats = processor.get_directory_stats()
        print(f"✅ System initialized successfully")
        print(f"   Total PDFs: {stats['total_pdfs']}")
        print(f"   Processed: {stats['processed']}")
        print(f"   Unprocessed: {stats['unprocessed']}")
        
        return True
    except Exception as e:
        print(f"❌ System test failed: {e}")
        return False

def main():
    """Run all diagnostic checks."""
    print("🔧 PDF OCR Processor - Troubleshooting")
    print("=" * 50)
    
    checks = [
        ("Python Version", check_python_version),
        ("Virtual Environment", check_virtual_environment),
        ("Dependencies", check_dependencies),
        ("Tesseract", check_tesseract),
        ("Poppler", check_poppler),
        ("Directories", check_directories),
        ("Permissions", check_permissions),
        ("PDF Files", check_pdf_files),
        ("System Test", run_quick_test)
    ]
    
    passed = 0
    total = len(checks)
    
    for check_name, check_func in checks:
        try:
            if check_func():
                passed += 1
        except Exception as e:
            print(f"❌ {check_name} check failed with error: {e}")
    
    print(f"\n{'='*50}")
    print(f"📊 Diagnostic Results: {passed}/{total} checks passed")
    
    if passed == total:
        print("🎉 All checks passed! System should be working.")
        print("\n📋 Try running:")
        print("   python main.py --once")
    else:
        print("⚠️  Some issues found. Please fix the errors above.")
        
        if passed >= 7:  # If most checks pass
            print("\n💡 Quick fixes to try:")
            print("   1. source venv/bin/activate")
            print("   2. pip install -r requirements.txt")
            print("   3. python main.py --once")

if __name__ == "__main__":
    main()
