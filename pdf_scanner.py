"""
PDF Scanner Module
Handles file collection and identification of PDF files to process.
"""

import os
import glob
from pathlib import Path
from typing import List, Tuple
import logging

class PDFScanner:
    """Scans directories for PDF files and manages file collection logic."""
    
    def __init__(self, input_dir: str, output_dir: str):
        """
        Initialize PDF scanner.
        
        Args:
            input_dir: Directory to scan for PDF files
            output_dir: Directory where processed files are saved
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.logger = logging.getLogger(__name__)
        
    def find_pdf_files(self, recursive: bool = True) -> List[Tuple[Path, Path]]:
        """
        Find all PDF files in the input directory.
        
        Args:
            recursive: Whether to search subdirectories recursively
            
        Returns:
            List of tuples (input_path, output_path) for each PDF file
        """
        pdf_files = []
        
        if recursive:
            # Search recursively in all subdirectories
            pattern = str(self.input_dir / "**" / "*.pdf")
            found_files = glob.glob(pattern, recursive=True)
        else:
            # Search only in the root input directory
            pattern = str(self.input_dir / "*.pdf")
            found_files = glob.glob(pattern)
        
        for pdf_path in found_files:
            pdf_path = Path(pdf_path)
            
            # Skip files that are already processed (have _editable suffix)
            if pdf_path.stem.endswith("_editable"):
                self.logger.info(f"Skipping already processed file: {pdf_path}")
                continue
            
            # Calculate relative path to maintain folder structure
            try:
                relative_path = pdf_path.relative_to(self.input_dir)
                output_path = self.output_dir / relative_path.with_suffix("_editable.pdf")
            except ValueError:
                # If file is not in input_dir, just use filename
                output_path = self.output_dir / f"{pdf_path.stem}_editable.pdf"
            
            # Create output directory if it doesn't exist
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            pdf_files.append((pdf_path, output_path))
            self.logger.debug(f"Found PDF: {pdf_path} -> {output_path}")
        
        self.logger.info(f"Found {len(pdf_files)} PDF files to process")
        return pdf_files
    
    def is_file_processed(self, input_path: Path) -> bool:
        """
        Check if a file has already been processed.
        
        Args:
            input_path: Path to the input PDF file
            
        Returns:
            True if file is already processed, False otherwise
        """
        # Calculate expected output path
        try:
            relative_path = input_path.relative_to(self.input_dir)
            output_path = self.output_dir / relative_path.with_suffix("_editable.pdf")
        except ValueError:
            output_path = self.output_dir / f"{input_path.stem}_editable.pdf"
        
        return output_path.exists()
    
    def get_processing_stats(self) -> dict:
        """
        Get statistics about files in the input directory.
        
        Returns:
            Dictionary with processing statistics
        """
        all_pdfs = []
        if self.input_dir.exists():
            pattern = str(self.input_dir / "**" / "*.pdf")
            all_pdfs = [Path(p) for p in glob.glob(pattern, recursive=True)]
        
        processed_count = sum(1 for pdf in all_pdfs if self.is_file_processed(pdf))
        unprocessed_count = len(all_pdfs) - processed_count
        
        return {
            "total_pdfs": len(all_pdfs),
            "processed": processed_count,
            "unprocessed": unprocessed_count,
            "input_directory": str(self.input_dir),
            "output_directory": str(self.output_dir)
        }
