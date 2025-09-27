#!/usr/bin/env python3
"""
Demo script for PDF OCR Batch Processor
Demonstrates the system capabilities with example usage.
"""

import os
import sys
from pathlib import Path

def create_sample_pdf():
    """Create a sample PDF for demonstration purposes."""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        sample_file = Path("input_pdfs/sample_document.pdf")
        sample_file.parent.mkdir(exist_ok=True)
        
        # Create a simple PDF with text
        c = canvas.Canvas(str(sample_file), pagesize=letter)
        c.drawString(100, 750, "Sample PDF Document for OCR Testing")
        c.drawString(100, 700, "This is a test document to demonstrate")
        c.drawString(100, 650, "the PDF OCR processing capabilities.")
        c.drawString(100, 600, "The text should be extracted and made searchable.")
        c.save()
        
        print(f"✅ Created sample PDF: {sample_file}")
        return True
        
    except ImportError:
        print("⚠️  reportlab not installed - cannot create sample PDF")
        print("   Install with: pip install reportlab")
        return False
    except Exception as e:
        print(f"❌ Failed to create sample PDF: {e}")
        return False

def run_demo():
    """Run a demonstration of the PDF OCR processor."""
    print("🎬 PDF OCR Batch Processor - Demo")
    print("=" * 50)
    
    # Check if input directory exists
    input_dir = Path("input_pdfs")
    if not input_dir.exists():
        print("📁 Creating input directory...")
        input_dir.mkdir(exist_ok=True)
    
    # Create sample PDF if none exist
    pdf_files = list(input_dir.glob("*.pdf"))
    if not pdf_files:
        print("📄 No PDF files found. Creating sample PDF...")
        if not create_sample_pdf():
            print("⚠️  Please add some PDF files to the input_pdfs directory manually")
            return
    
    # Show current status
    print(f"\n📊 Current Status:")
    print(f"   Input directory: {input_dir.absolute()}")
    print(f"   PDF files found: {len(list(input_dir.glob('*.pdf')))}")
    
    # Import and run the processor
    try:
        from batch_processor import BatchProcessor
        
        print("\n🔧 Initializing processor...")
        config = {
            'input_dir': 'input_pdfs',
            'output_dir': 'output_pdfs',
            'log_dir': 'logs'
        }
        processor = BatchProcessor(config)
        
        print("✅ Processor initialized successfully")
        
        # Get directory statistics
        stats = processor.get_directory_stats()
        print(f"\n📈 Directory Statistics:")
        print(f"   Total PDFs: {stats['total_pdfs']}")
        print(f"   Processed: {stats['processed']}")
        print(f"   Unprocessed: {stats['unprocessed']}")
        
        if stats['unprocessed'] > 0:
            print(f"\n🚀 Starting processing of {stats['unprocessed']} files...")
            
            # Run batch processing
            report = processor.process_batch()
            
            # Show results
            summary = report['processing_summary']
            print(f"\n📋 Processing Results:")
            print(f"   Successfully processed: {summary['successfully_processed']}")
            print(f"   Failed: {summary['failed']}")
            print(f"   Skipped: {summary['skipped']}")
            print(f"   Processing time: {summary['total_processing_time_seconds']:.1f} seconds")
            
            if summary['successfully_processed'] > 0:
                print(f"\n✅ Demo completed successfully!")
                print(f"   Check the 'output_pdfs' directory for processed files")
            else:
                print(f"\n⚠️  No files were processed successfully")
                
        else:
            print(f"\nℹ️  All files have already been processed")
            print(f"   Add new PDF files to process more")
        
    except ImportError as e:
        print(f"❌ Failed to import required modules: {e}")
        print("   Make sure all dependencies are installed: pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        print("   Check the error message and try running the system test: python test_system.py")

def show_usage_examples():
    """Show usage examples for the system."""
    print("\n📖 Usage Examples:")
    print("=" * 30)
    
    examples = [
        ("Basic processing", "python main.py"),
        ("Process with custom settings", "python main.py --dpi 600 --language eng+fra"),
        ("Generate text-only PDF", "python main.py --text-only"),
        ("Run once and exit", "python main.py --once"),
        ("Show statistics", "python main.py --stats"),
        ("Schedule daily at midnight", "python main.py --schedule '00:00'"),
        ("Verbose logging", "python main.py --verbose"),
        ("Test system", "python test_system.py"),
        ("Setup system", "python setup.py")
    ]
    
    for description, command in examples:
        print(f"   {description}:")
        print(f"     {command}")
        print()

def main():
    """Main demo function."""
    if len(sys.argv) > 1 and sys.argv[1] == "--examples":
        show_usage_examples()
        return
    
    # Run the demo
    run_demo()
    
    # Show usage examples
    show_usage_examples()
    
    print("🎯 Next Steps:")
    print("1. Add your own PDF files to the 'input_pdfs' directory")
    print("2. Run 'python main.py' to process them")
    print("3. Check results in the 'output_pdfs' directory")
    print("4. Review logs in the 'logs' directory for detailed information")

if __name__ == "__main__":
    main()
