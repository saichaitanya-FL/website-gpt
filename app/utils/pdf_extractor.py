import PyPDF2
import os
from typing import Dict, List
from pathlib import Path
from docx import Document
import docx2txt

class TextExtractor:
    def __init__(self):
        pass
    
    def extract_from_files(self, file_paths: List[str]) -> Dict[str, str]:
        """Extract text from multiple files (PDF, DOC, DOCX, TXT)"""
        extracted_texts = {}
        
        for file_path in file_paths:
            try:
                filename = Path(file_path).name
                text = self._extract_text_from_file(file_path)
                extracted_texts[filename] = text
                print(f"Extracted text from: {filename}")
            except Exception as e:
                print(f"Error extracting from {file_path}: {e}")
                extracted_texts[Path(file_path).name] = ""
        
        return extracted_texts
    
    def extract_from_directory(self, directory_path: str) -> Dict[str, str]:
        """Extract text from all supported files in a directory"""
        supported_files = []
        
        extensions = ['*.pdf', '*.docx', '*.txt', '*.rtf', '*.csv', '*.json', 
                     '*.xml', '*.html', '*.htm', '*.md', '*.rst', '*.log', '*.ini', 
                     '*.cfg', '*.conf', '*.yaml', '*.yml', '*.py', '*.js', '*.css', 
                     '*.sql', '*.sh', '*.bat', '*.ps1']
        
        for ext in extensions:
            for file_path in Path(directory_path).glob(ext):
                supported_files.append(str(file_path))
        
        return self.extract_from_files(supported_files)
    
    def _extract_text_from_file(self, file_path: str) -> str:
        """Extract text from file based on extension"""
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.pdf':
            return self._extract_from_pdf(file_path)
        elif file_ext == '.docx':
            return self._extract_from_docx(file_path)
        elif file_ext == '.rtf':
            return self._extract_from_rtf(file_path)
        elif file_ext in ['.txt', '.log', '.ini', '.cfg', '.conf', '.md', '.rst', 
                          '.py', '.js', '.css', '.sql', '.sh', '.bat', '.ps1', '.html', '.htm']:
            return self._extract_from_txt(file_path)
        elif file_ext in ['.csv']:
            return self._extract_from_csv(file_path)
        elif file_ext in ['.json']:
            return self._extract_from_json(file_path)
        elif file_ext in ['.xml']:
            return self._extract_from_xml(file_path)
        elif file_ext in ['.yaml', '.yml']:
            return self._extract_from_yaml(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return self._clean_text(text)
    
    def _extract_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        text = docx2txt.process(file_path)
        return self._clean_text(text)
    

    
    def _extract_from_txt(self, file_path: str) -> str:
        """Extract text from plain text files"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            text = file.read()
        return self._clean_text(text)
    
    def _extract_from_rtf(self, file_path: str) -> str:
        """Extract text from RTF file"""
        try:
            from striprtf.striprtf import rtf_to_text
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                rtf_content = file.read()
            text = rtf_to_text(rtf_content)
            return self._clean_text(text)
        except ImportError:
            # Fallback to plain text extraction
            return self._extract_from_txt(file_path)
    
    def _extract_from_csv(self, file_path: str) -> str:
        """Extract text from CSV file"""
        import csv
        text_lines = []
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            csv_reader = csv.reader(file)
            for row in csv_reader:
                text_lines.append(' '.join(row))
        return self._clean_text('\n'.join(text_lines))
    
    def _extract_from_json(self, file_path: str) -> str:
        """Extract text from JSON file"""
        import json
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            data = json.load(file)
        text = json.dumps(data, indent=2)
        return self._clean_text(text)
    
    def _extract_from_xml(self, file_path: str) -> str:
        """Extract text from XML file"""
        try:
            from bs4 import BeautifulSoup
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                content = file.read()
            soup = BeautifulSoup(content, 'xml')
            text = soup.get_text()
            return self._clean_text(text)
        except ImportError:
            # Fallback to plain text extraction
            return self._extract_from_txt(file_path)
    
    def _extract_from_yaml(self, file_path: str) -> str:
        """Extract text from YAML file"""
        try:
            import yaml
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                data = yaml.safe_load(file)
            text = yaml.dump(data, default_flow_style=False)
            return self._clean_text(text)
        except ImportError:
            # Fallback to plain text extraction
            return self._extract_from_txt(file_path)
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text"""
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        clean_text = '\n'.join(chunk for chunk in chunks if chunk)
        return clean_text