import os
import pandas as pd
import aiofiles
from fastapi import UploadFile
from typing import Dict, Optional
from app.config import settings

# Try both PyPDF2 and pypdf (pypdf is the modern replacement)
try:
    import PyPDF2
    HAS_PYPDF2 = True
except ImportError:
    HAS_PYPDF2 = False
    try:
        import pypdf as PyPDF2  # pypdf is API-compatible with PyPDF2
        HAS_PYPDF2 = True
    except ImportError:
        HAS_PYPDF2 = False


class DocumentProcessor:
    def __init__(self):
        self.upload_dir = settings.UPLOAD_DIR
        os.makedirs(self.upload_dir, exist_ok=True)
    
    async def save_uploaded_file(self, file: UploadFile, filename: str) -> str:
        """Save uploaded file to disk"""
        file_path = os.path.join(self.upload_dir, filename)
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        return file_path
    
    async def extract_text(self, file_path: str, file_type: str) -> str:
        """Extract text from uploaded document"""
        try:
            if file_type == "application/pdf":
                return await self._extract_pdf_text(file_path)
            elif file_type in ["application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", 
                              "application/vnd.ms-excel"]:
                return await self._extract_excel_text(file_path)
            elif file_type == "text/csv":
                return await self._extract_csv_text(file_path)
            else:
                # Try to read as text
                async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                    return await f.read()
        except Exception as e:
            raise Exception(f"Error extracting text: {str(e)}")
    
    async def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF"""
        if not HAS_PYPDF2:
            raise Exception("No PDF library available. Install pypdf2 or pypdf")
        
        text = ""
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text
    
    async def _extract_excel_text(self, file_path: str) -> str:
        """Extract text from Excel file"""
        text_parts = []
        try:
            excel_file = pd.ExcelFile(file_path)
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(excel_file, sheet_name=sheet_name)
                text_parts.append(f"Sheet: {sheet_name}\n")
                text_parts.append(df.to_string())
                text_parts.append("\n\n")
        except Exception as e:
            raise Exception(f"Error reading Excel: {str(e)}")
        return "\n".join(text_parts)
    
    async def _extract_csv_text(self, file_path: str) -> str:
        """Extract text from CSV file"""
        df = pd.read_csv(file_path)
        return df.to_string()
    
    def get_file_metadata(self, file_path: str) -> Dict:
        """Get metadata about uploaded file"""
        stat = os.stat(file_path)
        return {
            "size": stat.st_size,
            "modified": stat.st_mtime,
            "extension": os.path.splitext(file_path)[1]
        }

