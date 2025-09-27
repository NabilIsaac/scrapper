"""
Batch Processor Module
Main workflow orchestrator for processing multiple PDF files.
"""

import time
from pathlib import Path
from typing import List, Tuple, Dict, Any
import logging
from datetime import datetime
import json

from pdf_scanner import PDFScanner
from ocr_processor import OCRProcessor

class BatchProcessor:
    """Orchestrates the batch processing of PDF files."""
    
    def __init__(self, config: dict):
        """
        Initialize batch processor.
        
        Args:
            config: Configuration dictionary with keys:
                - input_dir: Directory containing input PDF files
                - output_dir: Directory for output processed files
                - log_dir: Directory for log files (default: "logs")
                - tesseract_path: Path to tesseract executable (optional)
                - language: OCR language code (default: 'eng')
        """
        self.input_dir = Path(config['input_dir'])
        self.output_dir = Path(config['output_dir'])
        self.log_dir = Path(config.get('log_dir', 'logs'))
        
        # Create directories if they don't exist
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize components
        self.scanner = PDFScanner(str(self.input_dir), str(self.output_dir))
        self.ocr_processor = OCRProcessor(
            config.get('tesseract_path'), 
            config.get('language', 'eng')
        )
        
        # Setup logging
        self.setup_logging()
        
        # Processing statistics
        self.stats = {
            'start_time': None,
            'end_time': None,
            'total_files': 0,
            'processed_successfully': 0,
            'failed': 0,
            'skipped': 0,
            'processing_time': 0
        }
        
        self.processed_files = []
        self.failed_files = []
        self.skipped_files = []
    
    def setup_logging(self):
        """Setup logging configuration."""
        log_file = self.log_dir / f"batch_processing_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Setup file handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        
        # Setup console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # Setup root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        root_logger.addHandler(file_handler)
        root_logger.addHandler(console_handler)
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Batch processor initialized. Log file: {log_file}")
    
    def process_single_file(self, input_path: Path, output_path: Path, text_only: bool = False) -> bool:
        """
        Process a single PDF file.
        
        Args:
            input_path: Path to input PDF
            output_path: Path to output PDF
            text_only: If True, create text-only PDF; if False, create searchable PDF with images
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.logger.info(f"Processing: {input_path.name}")
            
            # Check if already processed
            if self.scanner.is_file_processed(input_path):
                self.logger.info(f"Skipping already processed file: {input_path.name}")
                self.skipped_files.append(str(input_path))
                self.stats['skipped'] += 1
                return True
            
            # Process with OCR
            success = self.ocr_processor.process_pdf(input_path, output_path, text_only=text_only)
            
            if success:
                self.processed_files.append({
                    'input': str(input_path),
                    'output': str(output_path),
                    'timestamp': datetime.now().isoformat(),
                    'status': 'success'
                })
                self.stats['processed_successfully'] += 1
                self.logger.info(f"✓ Successfully processed: {input_path.name}")
            else:
                self.failed_files.append({
                    'input': str(input_path),
                    'timestamp': datetime.now().isoformat(),
                    'status': 'failed',
                    'error': 'OCR processing failed'
                })
                self.stats['failed'] += 1
                self.logger.error(f"✗ Failed to process: {input_path.name}")
            
            return success
            
        except Exception as e:
            error_msg = f"Unexpected error processing {input_path.name}: {e}"
            self.logger.error(error_msg)
            
            self.failed_files.append({
                'input': str(input_path),
                'timestamp': datetime.now().isoformat(),
                'status': 'failed',
                'error': str(e)
            })
            self.stats['failed'] += 1
            
            return False
    
    def process_batch(self, recursive: bool = True, dpi: int = 300, text_only: bool = False) -> Dict[str, Any]:
        """
        Process all PDF files in the input directory.
        
        Args:
            recursive: Whether to process files in subdirectories
            dpi: DPI for image conversion
            text_only: If True, create text-only PDFs; if False, create searchable PDFs with images
            
        Returns:
            Dictionary with processing results and statistics
        """
        self.stats['start_time'] = datetime.now()
        self.logger.info("Starting batch PDF processing")
        
        # Find all PDF files
        pdf_files = self.scanner.find_pdf_files(recursive)
        self.stats['total_files'] = len(pdf_files)
        
        if not pdf_files:
            self.logger.info("No PDF files found to process")
            self.stats['end_time'] = datetime.now()
            return self.get_processing_report()
        
        self.logger.info(f"Found {len(pdf_files)} PDF files to process")
        
        # Process each file
        for i, (input_path, output_path) in enumerate(pdf_files, 1):
            self.logger.info(f"Processing file {i}/{len(pdf_files)}: {input_path.name}")
            
            # Process the file
            success = self.process_single_file(input_path, output_path, text_only)
            
            # Log progress
            progress = (i / len(pdf_files)) * 100
            self.logger.info(f"Progress: {progress:.1f}% ({i}/{len(pdf_files)})")
        
        # Calculate final statistics
        self.stats['end_time'] = datetime.now()
        self.stats['processing_time'] = (
            self.stats['end_time'] - self.stats['start_time']
        ).total_seconds()
        
        # Generate and save report
        report = self.get_processing_report()
        self.save_processing_report(report)
        
        self.logger.info("Batch processing completed")
        return report
    
    def get_processing_report(self) -> Dict[str, Any]:
        """
        Generate a processing report with statistics and details.
        
        Returns:
            Dictionary with processing report
        """
        return {
            'processing_summary': {
                'start_time': self.stats['start_time'].isoformat() if self.stats['start_time'] else None,
                'end_time': self.stats['end_time'].isoformat() if self.stats['end_time'] else None,
                'total_processing_time_seconds': self.stats['processing_time'],
                'total_files_found': self.stats['total_files'],
                'successfully_processed': self.stats['processed_successfully'],
                'failed': self.stats['failed'],
                'skipped': self.stats['skipped']
            },
            'processed_files': self.processed_files,
            'failed_files': self.failed_files,
            'skipped_files': self.skipped_files,
            'configuration': {
                'input_directory': str(self.input_dir),
                'output_directory': str(self.output_dir),
                'log_directory': str(self.log_dir)
            }
        }
    
    def save_processing_report(self, report: Dict[str, Any]):
        """
        Save processing report to a JSON file.
        
        Args:
            report: Processing report dictionary
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = self.log_dir / f"processing_report_{timestamp}.json"
        
        try:
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2)
            
            self.logger.info(f"Processing report saved: {report_file}")
        except Exception as e:
            self.logger.error(f"Failed to save processing report: {e}")
    
    def get_directory_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the input and output directories.
        
        Returns:
            Dictionary with directory statistics
        """
        return self.scanner.get_processing_stats()
