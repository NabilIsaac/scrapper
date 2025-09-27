"""
OCR Processor Module
Handles OCR processing of PDF files using Tesseract.
"""

import os
import tempfile
from pathlib import Path
from typing import List, Tuple, Optional
import logging

import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import cv2
import numpy as np
from PyPDF2 import PdfReader, PdfWriter
import fitz  # PyMuPDF for better PDF handling

class OCRProcessor:
    """Handles OCR processing of PDF files."""
    
    def __init__(self, tesseract_path: Optional[str] = None, language: str = 'eng'):
        """
        Initialize OCR processor.
        
        Args:
            tesseract_path: Path to tesseract executable (auto-detected if None)
            language: OCR language code (default: 'eng')
        """
        self.language = language
        self.logger = logging.getLogger(__name__)
        
        # Set tesseract path if provided
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        # Verify tesseract is available
        try:
            pytesseract.get_tesseract_version()
            self.logger.info(f"Tesseract version: {pytesseract.get_tesseract_version()}")
        except Exception as e:
            self.logger.error(f"Tesseract not found: {e}")
            raise
    
    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image to improve OCR accuracy.
        
        Args:
            image: PIL Image to preprocess
            
        Returns:
            Preprocessed PIL Image
        """
        # Convert to numpy array for OpenCV processing
        img_array = np.array(image)
        
        # Convert to grayscale if needed
        if len(img_array.shape) == 3:
            img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Apply denoising
        img_array = cv2.fastNlMeansDenoising(img_array)
        
        # Apply adaptive thresholding
        img_array = cv2.adaptiveThreshold(
            img_array, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        # Convert back to PIL Image
        return Image.fromarray(img_array)
    
    def extract_text_from_image(self, image: Image.Image) -> str:
        """
        Extract text from an image using OCR.
        
        Args:
            image: PIL Image to extract text from
            
        Returns:
            Extracted text string
        """
        try:
            # Preprocess image for better OCR
            processed_image = self.preprocess_image(image)
            
            # Perform OCR
            text = pytesseract.image_to_string(
                processed_image, 
                lang=self.language,
                config='--psm 6'  # Assume uniform block of text
            )
            
            return text.strip()
        except Exception as e:
            self.logger.error(f"OCR extraction failed: {e}")
            return ""
    
    def extract_text_with_coordinates(self, image: Image.Image) -> List[dict]:
        """
        Extract text with coordinates from an image.
        
        Args:
            image: PIL Image to extract text from
            
        Returns:
            List of dictionaries with text and bounding box information
        """
        try:
            # Preprocess image
            processed_image = self.preprocess_image(image)
            
            # Get detailed OCR data
            data = pytesseract.image_to_data(
                processed_image, 
                lang=self.language,
                config='--psm 6',
                output_type=pytesseract.Output.DICT
            )
            
            # Filter out empty text and organize data
            text_blocks = []
            for i in range(len(data['text'])):
                if int(data['conf'][i]) > 30:  # Confidence threshold
                    text = data['text'][i].strip()
                    if text:
                        text_blocks.append({
                            'text': text,
                            'x': data['left'][i],
                            'y': data['top'][i],
                            'width': data['width'][i],
                            'height': data['height'][i],
                            'confidence': data['conf'][i]
                        })
            
            return text_blocks
        except Exception as e:
            self.logger.error(f"OCR with coordinates failed: {e}")
            return []
    
    def process_pdf_to_images(self, pdf_path: Path, dpi: int = 300) -> List[Image.Image]:
        """
        Convert PDF pages to images for OCR processing.
        
        Args:
            pdf_path: Path to PDF file
            dpi: DPI for image conversion (higher = better quality, slower)
            
        Returns:
            List of PIL Images
        """
        try:
            self.logger.info(f"Converting PDF to images: {pdf_path}")
            images = convert_from_path(
                pdf_path, 
                dpi=dpi,
                first_page=None,
                last_page=None,
                fmt='RGB'
            )
            self.logger.info(f"Converted {len(images)} pages to images")
            return images
        except Exception as e:
            self.logger.error(f"PDF to image conversion failed: {e}")
            return []
    
    def create_text_pdf(self, text_blocks_list: List[List[dict]], 
                       output_path: Path, page_width: float = 612, page_height: float = 792) -> bool:
        """
        Create a clean text-only PDF from extracted text blocks.
        
        Args:
            text_blocks_list: List of text blocks for each page
            output_path: Path for output PDF
            page_width: Width of PDF page in points (default: 8.5 inches)
            page_height: Height of PDF page in points (default: 11 inches)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create a new PDF document
            doc = fitz.open()
            
            # Combine all text from all pages
            all_text = []
            for page_blocks in text_blocks_list:
                # Sort text blocks by position (top to bottom, left to right)
                sorted_blocks = sorted(page_blocks, key=lambda x: (x['y'], x['x']))
                
                page_text = []
                for block in sorted_blocks:
                    if block['text'].strip():
                        page_text.append(block['text'].strip())
                
                if page_text:
                    all_text.extend(page_text)
                    all_text.append("")  # Add empty line between pages
            
            if not all_text:
                self.logger.warning("No text extracted from PDF")
                # Create a page with a message
                page = doc.new_page(width=page_width, height=page_height)
                page.insert_text(
                    (50, 100),  # Position (x, y)
                    "No text was extracted from this PDF.",
                    fontsize=12,
                    color=(0, 0, 0)
                )
                doc.save(str(output_path))
                doc.close()
                return False
            
            # Create a single page with all the text
            page = doc.new_page(width=page_width, height=page_height)
            
            # Join all text with newlines
            full_text = "\n".join(all_text)
            
            # Log the extracted text for debugging
            self.logger.info(f"Extracted text preview: {full_text[:200]}...")
            
            # Insert text with proper formatting
            font_size = 10  # Smaller font to fit more text
            margin = 40  # Smaller margins for more text space
            
            # Use textbox insertion for better formatting across full page width
            text_rect = fitz.Rect(margin, margin, page_width - margin, page_height - margin)
            
            # Use advanced text formatting with justified alignment and proper spacing
            y_position = margin
            line_height = font_size * 1.3
            max_width = page_width - (2 * margin)
            
            # Process text in paragraphs for better formatting
            paragraphs = [p.strip() for p in full_text.split('\n\n') if p.strip()]
            
            self.logger.info(f"Processing {len(paragraphs)} paragraphs for justified formatting")
            
            current_page = page
            
            def justify_line(line, width):
                """Justify a line of text by adding spaces between words."""
                words = line.split()
                if len(words) <= 1:
                    return line
                
                total_spaces_needed = width - len(''.join(words))
                gaps = len(words) - 1
                
                if gaps == 0:
                    return line
                
                base_spaces = total_spaces_needed // gaps
                extra_spaces = total_spaces_needed % gaps
                
                justified_words = [words[0]]
                for i in range(1, len(words)):
                    spaces = base_spaces
                    if i <= extra_spaces:
                        spaces += 1
                    justified_words.append(' ' * spaces + words[i])
                
                return ''.join(justified_words)
            
            def wrap_paragraph(paragraph, max_chars_per_line):
                """Wrap paragraph into lines that fit within max_chars_per_line."""
                words = paragraph.split()
                lines = []
                current_line = ""
                
                for word in words:
                    test_line = current_line + (" " if current_line else "") + word
                    if len(test_line) <= max_chars_per_line:
                        current_line = test_line
                    else:
                        if current_line:
                            lines.append(current_line)
                            current_line = word
                        else:
                            # Single word longer than line, force it
                            lines.append(word)
                            current_line = ""
                
                if current_line:
                    lines.append(current_line)
                
                return lines
            
            # Estimate characters per line based on font size and page width
            chars_per_line = int(max_width / (font_size * 0.5))
            
            for paragraph in paragraphs:
                # Check if we need a new page
                estimated_lines = len(paragraph) // chars_per_line + 1
                if y_position + (estimated_lines * line_height) > page_height - margin:
                    current_page = doc.new_page(width=page_width, height=page_height)
                    y_position = margin
                
                # Wrap paragraph into lines
                lines = wrap_paragraph(paragraph, chars_per_line)
                
                # Insert each line with justified formatting
                for i, line in enumerate(lines):
                    if y_position > page_height - margin:
                        current_page = doc.new_page(width=page_width, height=page_height)
                        y_position = margin
                    
                    if line.strip():
                        # Justify all lines except the last line of each paragraph
                        if i < len(lines) - 1 and len(line.split()) > 1:
                            justified_line = justify_line(line, chars_per_line)
                        else:
                            justified_line = line
                        
                        current_page.insert_text(
                            (margin, y_position),
                            justified_line,
                            fontsize=font_size,
                            color=(0, 0, 0)
                        )
                    
                    y_position += line_height
                
                # Add space between paragraphs
                y_position += line_height * 0.3
            
            # Save the PDF
            doc.save(str(output_path))
            doc.close()
            
            self.logger.info(f"Created text-only PDF: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create text PDF: {e}")
            return False

    def create_searchable_pdf(self, images: List[Image.Image], text_blocks_list: List[List[dict]], 
                            output_path: Path) -> bool:
        """
        Create a searchable PDF from images and extracted text.
        
        Args:
            images: List of PIL Images (PDF pages)
            text_blocks_list: List of text blocks for each page
            output_path: Path for output PDF
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create a new PDF document
            doc = fitz.open()
            
            for page_idx, (image, text_blocks) in enumerate(zip(images, text_blocks_list)):
                # Create a new page with the same dimensions as the image
                page = doc.new_page(width=image.width, height=image.height)
                
                # Insert the original image as background
                # Convert PIL image to bytes in a format that PyMuPDF can handle
                import io
                img_buffer = io.BytesIO()
                image.save(img_buffer, format='PNG')
                img_bytes = img_buffer.getvalue()
                page.insert_image(fitz.Rect(0, 0, image.width, image.height), stream=img_bytes)
                
                # Add text blocks as invisible text for searchability
                for block in text_blocks:
                    if block['text']:
                        # Create text rectangle
                        rect = fitz.Rect(
                            block['x'], 
                            block['y'], 
                            block['x'] + block['width'], 
                            block['y'] + block['height']
                        )
                        
                        # Insert invisible text
                        page.insert_text(
                            rect.tl,  # Top-left point
                            block['text'],
                            fontsize=block['height'] * 0.8,  # Approximate font size
                            color=(1, 1, 1),  # White text (invisible on white background)
                            overlay=False
                        )
            
            # Save the PDF
            doc.save(str(output_path))
            doc.close()
            
            self.logger.info(f"Created searchable PDF: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create searchable PDF: {e}")
            return False
    
    def process_pdf(self, input_path: Path, output_path: Path, dpi: int = 300, text_only: bool = False) -> bool:
        """
        Process a single PDF file through OCR.
        
        Args:
            input_path: Path to input PDF
            output_path: Path to output PDF
            dpi: DPI for image conversion
            text_only: If True, create text-only PDF; if False, create searchable PDF with images
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.logger.info(f"Processing PDF: {input_path}")
            
            # Convert PDF to images
            images = self.process_pdf_to_images(input_path, dpi)
            if not images:
                return False
            
            # Extract text from each page
            all_text_blocks = []
            for i, image in enumerate(images):
                self.logger.info(f"Processing page {i + 1}/{len(images)}")
                text_blocks = self.extract_text_with_coordinates(image)
                all_text_blocks.append(text_blocks)
                
                # Log some extracted text for debugging
                page_text = " ".join([block['text'] for block in text_blocks])
                self.logger.debug(f"Page {i + 1} extracted text preview: {page_text[:100]}...")
            
            # Create PDF based on mode
            if text_only:
                success = self.create_text_pdf(all_text_blocks, output_path)
            else:
                success = self.create_searchable_pdf(images, all_text_blocks, output_path)
            
            if success:
                self.logger.info(f"Successfully processed: {input_path} -> {output_path}")
            else:
                self.logger.error(f"Failed to process: {input_path}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Error processing PDF {input_path}: {e}")
            return False
