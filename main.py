#!/usr/bin/env python3
"""
PDF OCR Batch Processor
Main script for processing PDF files through OCR to make them searchable and editable.
"""

import argparse
import sys
import time
import schedule
from pathlib import Path
from typing import Optional
import logging

from batch_processor import BatchProcessor

def add_directory_arguments(parser):
    """Add directory-related arguments to parser."""
    parser.add_argument(
        '--input', '-i',
        type=str,
        default='input_pdfs',
        help='Input directory containing PDF files (default: input_pdfs)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default='output_pdfs',
        help='Output directory for processed files (default: output_pdfs)'
    )
    
    parser.add_argument(
        '--logs', '-l',
        type=str,
        default='logs',
        help='Log directory (default: logs)'
    )

def add_processing_arguments(parser):
    """Add processing-related arguments to parser."""
    parser.add_argument(
        '--dpi',
        type=int,
        default=300,
        help='DPI for PDF to image conversion (default: 300)'
    )
    
    parser.add_argument(
        '--language',
        type=str,
        default='eng',
        help='OCR language code (default: eng). Use + for multiple languages (e.g., eng+fra)'
    )
    
    parser.add_argument(
        '--tesseract-path',
        type=str,
        help='Path to tesseract executable (auto-detected if not provided)'
    )

def add_operation_arguments(parser):
    """Add operation mode arguments to parser."""
    parser.add_argument(
        '--once',
        action='store_true',
        help='Run processing once and exit'
    )
    
    parser.add_argument(
        '--schedule',
        type=str,
        help='Schedule processing at specific time (format: HH:MM, e.g., 00:00 for midnight)'
    )
    
    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show directory statistics and exit'
    )
    
    parser.add_argument(
        '--no-recursive',
        action='store_true',
        help='Do not process files in subdirectories'
    )
    
    parser.add_argument(
        '--text-only',
        action='store_true',
        help='Generate clean text-only PDF instead of searchable PDF with images'
    )

def add_logging_arguments(parser):
    """Add logging-related arguments to parser."""
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress console output'
    )

def setup_argument_parser() -> argparse.ArgumentParser:
    """Setup command line argument parser."""
    parser = argparse.ArgumentParser(
        description="PDF OCR Batch Processor - Convert scanned PDFs to searchable, editable PDFs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process all PDFs in input_pdfs folder
  python main.py

  # Process with custom directories
  python main.py --input /path/to/pdfs --output /path/to/output

  # Run once with verbose logging
  python main.py --verbose --once

  # Schedule daily processing at midnight
  python main.py --schedule "00:00"

  # Process with custom DPI and language
  python main.py --dpi 600 --language eng+fra

  # Show directory statistics
  python main.py --stats
        """
    )
    
    add_directory_arguments(parser)
    add_processing_arguments(parser)
    add_operation_arguments(parser)
    add_logging_arguments(parser)
    
    return parser

def setup_logging(verbose: bool, quiet: bool):
    """Setup logging configuration."""
    if quiet:
        logging.getLogger().setLevel(logging.ERROR)
    elif verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    else:
        logging.getLogger().setLevel(logging.INFO)

def show_stats(processor: BatchProcessor):
    """Display directory statistics."""
    stats = processor.get_directory_stats()
    
    print("\n" + "="*60)
    print("PDF OCR Processor - Directory Statistics")
    print("="*60)
    print(f"Input Directory:  {stats['input_directory']}")
    print(f"Output Directory: {stats['output_directory']}")
    print(f"Total PDFs:       {stats['total_pdfs']}")
    print(f"Processed:        {stats['processed']}")
    print(f"Unprocessed:      {stats['unprocessed']}")
    
    if stats['total_pdfs'] > 0:
        progress = (stats['processed'] / stats['total_pdfs']) * 100
        print(f"Progress:         {progress:.1f}%")
    
    print("="*60)

def run_processing(processor: BatchProcessor, args) -> bool:
    """Run the processing workflow."""
    try:
        print(f"\nStarting PDF OCR processing...")
        print(f"Input:  {args.input}")
        print(f"Output: {args.output}")
        print(f"DPI:    {args.dpi}")
        print(f"Language: {args.language}")
        print("-" * 50)
        
        # Run batch processing
        report = processor.process_batch(
            recursive=not args.no_recursive,
            dpi=args.dpi,
            text_only=args.text_only
        )
        
        # Display results
        summary = report['processing_summary']
        print(f"\nProcessing Complete!")
        print(f"Total files:      {summary['total_files_found']}")
        print(f"Successfully processed: {summary['successfully_processed']}")
        print(f"Failed:           {summary['failed']}")
        print(f"Skipped:          {summary['skipped']}")
        print(f"Processing time:  {summary['total_processing_time_seconds']:.1f} seconds")
        
        if summary['failed'] > 0:
            print(f"\n⚠️  {summary['failed']} files failed to process. Check logs for details.")
            return False
        else:
            print(f"\n✅ All files processed successfully!")
            return True
            
    except KeyboardInterrupt:
        print(f"\n⏹️  Processing interrupted by user")
        return False
    except Exception as e:
        print(f"\n❌ Error during processing: {e}")
        logging.error(f"Processing error: {e}", exc_info=True)
        return False

def validate_arguments(args):
    """Validate command line arguments."""
    input_dir = Path(args.input)
    if not input_dir.exists():
        print(f"❌ Input directory does not exist: {input_dir}")
        sys.exit(1)
    return input_dir

def initialize_processor(args):
    """Initialize the batch processor with given arguments."""
    try:
        config = {
            'input_dir': args.input,
            'output_dir': args.output,
            'log_dir': args.logs,
            'tesseract_path': args.tesseract_path,
            'language': args.language
        }
        return BatchProcessor(config)
    except Exception as e:
        print(f"❌ Failed to initialize processor: {e}")
        if "tesseract" in str(e).lower():
            print("\n💡 Make sure Tesseract is installed and accessible.")
            print("   On macOS: brew install tesseract")
            print("   On Ubuntu: sudo apt-get install tesseract-ocr")
            print("   On Windows: Download from GitHub releases")
        sys.exit(1)

def run_scheduled_processing(args):
    """Run processing in scheduled mode."""
    print(f"📅 Scheduling processing at {args.schedule} daily...")
    print("Press Ctrl+C to stop the scheduler")
    
    config = {
        'input_dir': args.input,
        'output_dir': args.output,
        'log_dir': args.logs,
        'tesseract_path': args.tesseract_path,
        'language': args.language
    }
    processor = BatchProcessor(config)
    
    def scheduled_job():
        print(f"\n🕐 Running scheduled processing at {time.strftime('%Y-%m-%d %H:%M:%S')}")
        run_processing(processor, args)
    
    schedule.every().day.at(args.schedule).do(scheduled_job)
    
    # Run immediately first
    scheduled_job()
    
    # Keep running
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        print(f"\n⏹️  Scheduler stopped by user")

def main():
    """Main entry point."""
    parser = setup_argument_parser()
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.verbose, args.quiet)
    
    # Validate arguments
    validate_arguments(args)
    
    # Handle different operation modes
    if args.stats:
        processor = initialize_processor(args)
        show_stats(processor)
        return
    
    if args.once:
        # Run once and exit
        processor = initialize_processor(args)
        success = run_processing(processor, args)
        sys.exit(0 if success else 1)
    
    if args.schedule:
        # Schedule processing
        run_scheduled_processing(args)
    
    else:
        # Default: run once
        processor = initialize_processor(args)
        success = run_processing(processor, args)
        sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
