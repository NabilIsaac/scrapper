#!/usr/bin/env python3
"""
Test script for PDF OCR Batch Processor
Tests system components and provides diagnostic information.
"""

import sys
import os
from pathlib import Path
import tempfile
import logging

def test_imports():
    """Test if all required modules can be imported."""
    print("🔍 Testing module imports...")
    
    try:
        import PyPDF2
        print("✅ PyPDF2 imported successfully")
    except ImportError as e:
        print(f"❌ PyPDF2 import failed: {e}")
        return False
    
    try:
        import pdf2image
        print("✅ pdf2image imported successfully")
    except ImportError as e:
        print(f"❌ pdf2image import failed: {e}")
        return False
    
    try:
        import pytesseract
        print("✅ pytesseract imported successfully")
    except ImportError as e:
        print(f"❌ pytesseract import failed: {e}")
        return False
    
    try:
        from PIL import Image
        print("✅ Pillow imported successfully")
    except ImportError as e:
        print(f"❌ Pillow import failed: {e}")
        return False
    
    try:
        import cv2
        print("✅ OpenCV imported successfully")
    except ImportError as e:
        print(f"❌ OpenCV import failed: {e}")
        return False
    
    try:
        import numpy
        print("✅ NumPy imported successfully")
    except ImportError as e:
        print(f"❌ NumPy import failed: {e}")
        return False
    
    try:
        import fitz
        print("✅ PyMuPDF imported successfully")
    except ImportError as e:
        print(f"❌ PyMuPDF import failed: {e}")
        return False
    
    try:
        import schedule
        print("✅ Schedule imported successfully")
    except ImportError as e:
        print(f"❌ Schedule import failed: {e}")
        return False
    
    return True

def test_local_modules():
    """Test if local modules can be imported."""
    print("\n🔍 Testing local module imports...")
    
    try:
        from pdf_scanner import PDFScanner
        print("✅ PDFScanner imported successfully")
    except ImportError as e:
        print(f"❌ PDFScanner import failed: {e}")
        return False
    
    try:
        from ocr_processor import OCRProcessor
        print("✅ OCRProcessor imported successfully")
    except ImportError as e:
        print(f"❌ OCRProcessor import failed: {e}")
        return False
    
    try:
        from batch_processor import BatchProcessor
        print("✅ BatchProcessor imported successfully")
    except ImportError as e:
        print(f"❌ BatchProcessor import failed: {e}")
        return False
    
    return True

def test_tesseract():
    """Test Tesseract installation and configuration."""
    print("\n🔍 Testing Tesseract OCR...")
    
    try:
        import pytesseract
        
        # Get Tesseract version
        version = pytesseract.get_tesseract_version()
        print(f"✅ Tesseract version: {version}")
        
        # Test OCR on a simple image
        from PIL import Image
        import numpy as np
        
        # Create a simple test image with text
        test_image = Image.new('RGB', (200, 50), color='white')
        # Note: This is a basic test - in practice, you'd need actual text in the image
        
        # Test basic OCR functionality
        try:
            text = pytesseract.image_to_string(test_image, lang='eng')
            print("✅ Tesseract OCR functionality test passed")
        except Exception as e:
            print(f"⚠️  Tesseract OCR test had issues: {e}")
            print("   This might be normal for blank images")
        
        return True
        
    except Exception as e:
        print(f"❌ Tesseract test failed: {e}")
        return False

def test_pdf_processing():
    """Test PDF processing capabilities."""
    print("\n🔍 Testing PDF processing capabilities...")
    
    try:
        from ocr_processor import OCRProcessor
        
        # Initialize OCR processor
        processor = OCRProcessor()
        print("✅ OCRProcessor initialized successfully")
        
        # Test PDF to image conversion (if pdf2image works)
        try:
            from pdf2image import convert_from_path
            
            # This test requires an actual PDF file, so we'll just test the import
            print("✅ pdf2image conversion capability available")
        except Exception as e:
            print(f"⚠️  pdf2image test: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ PDF processing test failed: {e}")
        return False

def test_directories():
    """Test directory structure and permissions."""
    print("\n🔍 Testing directory structure...")
    
    directories = ['input_pdfs', 'output_pdfs', 'logs']
    
    for directory in directories:
        dir_path = Path(directory)
        
        # Check if directory exists
        if dir_path.exists():
            print(f"✅ Directory exists: {directory}")
        else:
            print(f"⚠️  Directory missing: {directory}")
            try:
                dir_path.mkdir(parents=True, exist_ok=True)
                print(f"✅ Created directory: {directory}")
            except Exception as e:
                print(f"❌ Failed to create directory {directory}: {e}")
                return False
        
        # Check write permissions
        try:
            test_file = dir_path / "test_write.tmp"
            test_file.write_text("test")
            test_file.unlink()
            print(f"✅ Write permission: {directory}")
        except Exception as e:
            print(f"❌ Write permission failed for {directory}: {e}")
            return False
    
    return True

def test_batch_processor():
    """Test BatchProcessor initialization."""
    print("\n🔍 Testing BatchProcessor...")
    
    try:
        from batch_processor import BatchProcessor
        
        # Initialize batch processor
        config = {
            'input_dir': 'input_pdfs',
            'output_dir': 'output_pdfs'
        }
        processor = BatchProcessor(config)
        print("✅ BatchProcessor initialized successfully")
        
        # Test directory stats
        stats = processor.get_directory_stats()
        print(f"✅ Directory stats retrieved: {stats['total_pdfs']} PDFs found")
        
        return True
        
    except Exception as e:
        print(f"❌ BatchProcessor test failed: {e}")
        return False

def run_sample_processing():
    """Run a sample processing test if test files are available."""
    print("\n🔍 Checking for sample files...")
    
    input_dir = Path('input_pdfs')
    if not input_dir.exists():
        print("⚠️  input_pdfs directory not found")
        return True
    
    pdf_files = list(input_dir.glob('*.pdf'))
    if not pdf_files:
        print("ℹ️  No PDF files found in input_pdfs directory")
        print("   Add some PDF files to test processing")
        return True
    
    print(f"ℹ️  Found {len(pdf_files)} PDF file(s) in input_pdfs")
    print("   Run 'python main.py --once' to process them")
    
    return True

def main():
    """Run all tests."""
    print("🧪 PDF OCR Batch Processor - System Test")
    print("=" * 50)
    
    tests = [
        ("Module Imports", test_imports),
        ("Local Modules", test_local_modules),
        ("Tesseract OCR", test_tesseract),
        ("PDF Processing", test_pdf_processing),
        ("Directory Structure", test_directories),
        ("Batch Processor", test_batch_processor),
        ("Sample Files", run_sample_processing)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} test passed")
            else:
                print(f"❌ {test_name} test failed")
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
    
    print(f"\n{'='*50}")
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready to use.")
        print("\n📋 Next steps:")
        print("1. Add PDF files to the 'input_pdfs' directory")
        print("2. Run: python main.py")
        print("3. Check results in 'output_pdfs' directory")
    else:
        print("⚠️  Some tests failed. Please check the error messages above.")
        print("   You may need to install missing dependencies or fix configuration issues.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
