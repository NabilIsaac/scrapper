# PDF OCR Batch Processor

A comprehensive Python application that automatically converts scanned PDF files into searchable, editable PDFs using OCR (Optical Character Recognition) technology.

## Features

- 🔍 **Automatic OCR Processing**: Converts scanned PDFs to searchable text
- 📁 **Batch Processing**: Processes multiple PDFs in a single run
- 🗂️ **Folder Structure Preservation**: Maintains original directory structure
- 📊 **Progress Tracking**: Real-time progress updates and detailed logging
- ⏰ **Scheduled Processing**: Run automatically at specified times
- 🚫 **Duplicate Prevention**: Skips already processed files
- 📈 **Statistics & Reporting**: Detailed processing reports and statistics
- 🌍 **Multi-language Support**: Supports multiple OCR languages
- 🎛️ **Configurable**: Customizable DPI, language, and processing options

## Workflow

1. **File Collection**: Scans the `/input_pdfs` folder for PDF files
2. **OCR Processing**: Extracts text from each PDF using Tesseract OCR
3. **PDF Reconstruction**: Creates searchable PDFs with invisible text overlay
4. **Output Management**: Saves processed files to `/output_pdfs` with `_editable` suffix
5. **Logging**: Generates detailed logs and processing reports

## Installation

### Prerequisites

1. **Python 3.8+**
2. **Tesseract OCR**

#### Installing Tesseract

**macOS:**
```bash
brew install tesseract
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

**Windows:**
- Download from [GitHub releases](https://github.com/UB-Mannheim/tesseract/wiki)
- Add to PATH environment variable

#### Installing Additional Language Packs

**macOS:**
```bash
brew install tesseract-lang
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr-fra tesseract-ocr-deu tesseract-ocr-spa
```

### Python Dependencies

1. **Clone or download the project files**

2. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

## Quick Start

### 1. Basic Setup

```bash
# Create input directory and add your PDF files
mkdir input_pdfs
cp your-scanned-pdfs/*.pdf input_pdfs/

# Run the processor
python main.py
```

### 2. Check Results

```bash
# View processed files
ls output_pdfs/

# Check processing statistics
python main.py --stats
```

## Usage

### Command Line Options

```bash
python main.py [OPTIONS]
```

#### Basic Options

- `--input, -i PATH`: Input directory (default: `input_pdfs`)
- `--output, -o PATH`: Output directory (default: `output_pdfs`)
- `--logs, -l PATH`: Log directory (default: `logs`)
- `--once`: Run processing once and exit
- `--stats`: Show directory statistics and exit

#### Processing Options

- `--dpi N`: DPI for PDF conversion (default: 300, higher = better quality, slower)
- `--language LANG`: OCR language code (default: `eng`)
- `--tesseract-path PATH`: Path to tesseract executable
- `--no-recursive`: Don't process subdirectories
- `--text-only`: Generate clean text-only PDF instead of searchable PDF with images

#### Logging Options

- `--verbose, -v`: Enable verbose logging
- `--quiet, -q`: Suppress console output

#### Scheduling

- `--schedule TIME`: Schedule daily processing (format: HH:MM, e.g., `00:00`)

### Examples

#### Basic Processing
```bash
# Process all PDFs in input_pdfs folder
python main.py

# Process with custom directories
python main.py --input /path/to/pdfs --output /path/to/output
```

#### Advanced Processing
```bash
# High-quality processing with French language support
python main.py --dpi 600 --language eng+fra --verbose

# Generate clean text-only PDF
python main.py --text-only

# Process only root directory (no subdirectories)
python main.py --no-recursive --once
```

#### Scheduled Processing
```bash
# Run daily at midnight
python main.py --schedule "00:00"

# Run daily at 2 AM
python main.py --schedule "02:00"
```

#### Statistics and Monitoring
```bash
# Check processing status
python main.py --stats

# Quiet processing with minimal output
python main.py --quiet
```

## Directory Structure

```
scrapper/
├── input_pdfs/           # Place your scanned PDFs here
│   ├── document1.pdf
│   ├── folder1/
│   │   └── document2.pdf
│   └── ...
├── output_pdfs/          # Processed files appear here
│   ├── document1_editable.pdf
│   ├── folder1/
│   │   └── document2_editable.pdf
│   └── ...
├── logs/                 # Processing logs and reports
│   ├── batch_processing_YYYYMMDD_HHMMSS.log
│   └── processing_report_YYYYMMDD_HHMMSS.json
├── main.py              # Main application script
├── batch_processor.py   # Batch processing orchestrator
├── ocr_processor.py     # OCR processing logic
├── pdf_scanner.py       # File scanning utilities
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Configuration

### Environment Variables

Create a `config.env` file (copy from `config.env.example`):

```bash
# Tesseract Configuration
TESSERACT_PATH=/usr/local/bin/tesseract
OCR_LANGUAGE=eng

# Processing Configuration
DEFAULT_DPI=300
RECURSIVE_PROCESSING=true

# Logging
LOG_LEVEL=INFO
LOG_DIRECTORY=logs
```

### Language Support

The processor supports multiple OCR languages. Common language codes:

- `eng`: English
- `fra`: French
- `deu`: German
- `spa`: Spanish
- `ita`: Italian
- `por`: Portuguese
- `rus`: Russian
- `chi_sim`: Chinese (Simplified)

For multiple languages, use `+` separator:
```bash
python main.py --language eng+fra+deu
```

## Output Files

### Processed PDFs

- Original filename + `_editable` suffix
- **Default mode**: Searchable text overlay (invisible) with preserved original formatting and images
- **Text-only mode**: Clean, formatted text-only PDF with extracted content
- Same folder structure as input

### Log Files

- **Processing Logs**: Detailed processing information
- **JSON Reports**: Machine-readable processing statistics
- **Error Logs**: Detailed error information for troubleshooting

## Troubleshooting

### Common Issues

#### Tesseract Not Found
```
Error: Tesseract not found
```
**Solution:** Install Tesseract and ensure it's in your PATH, or specify the path:
```bash
python main.py --tesseract-path /usr/local/bin/tesseract
```

#### Permission Errors
```
PermissionError: [Errno 13] Permission denied
```
**Solution:** Check file permissions and ensure you have write access to output directories.

#### Memory Issues
```
MemoryError: Unable to allocate array
```
**Solution:** Reduce DPI setting:
```bash
python main.py --dpi 150
```

#### Poor OCR Quality
**Solutions:**
1. Increase DPI: `--dpi 600`
2. Use appropriate language: `--language fra`
3. Check PDF quality (scan resolution, contrast)

### Log Analysis

Check log files for detailed error information:
```bash
# View latest log
ls -la logs/
tail -f logs/batch_processing_*.log

# View processing report
cat logs/processing_report_*.json
```

## Performance Tips

1. **DPI Settings**: Balance quality vs. speed
   - 150 DPI: Fast processing, lower quality
   - 300 DPI: Good balance (default)
   - 600 DPI: High quality, slower processing

2. **Batch Size**: Process files in smaller batches for large collections

3. **Language Selection**: Use specific languages instead of auto-detection

4. **Hardware**: More CPU cores and RAM improve processing speed

## API Usage

You can also use the modules programmatically:

```python
from batch_processor import BatchProcessor

# Initialize processor
processor = BatchProcessor(
    input_dir="input_pdfs",
    output_dir="output_pdfs",
    language="eng"
)

# Run batch processing
report = processor.process_batch()

# Get statistics
stats = processor.get_directory_stats()
print(f"Processed {stats['processed']} of {stats['total_pdfs']} files")
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review log files for error details
3. Create an issue with detailed information about your setup and the problem

## Changelog

### Version 1.0.0
- Initial release
- Basic OCR processing functionality
- Batch processing support
- Scheduling capabilities
- Comprehensive logging and reporting
