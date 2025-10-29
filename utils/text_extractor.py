import requests
from bs4 import BeautifulSoup
import PyPDF2
from docx import Document
import io

class TextExtractor:
    def extract_from_url(self, url):
        try:
            response = requests.get(url)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text and clean it
            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text
            
        except Exception as e:
            raise Exception(f"Error extracting text from URL: {str(e)}")
    
    def extract_from_file(self, file):
        try:
            filename = file.filename.lower()
            content = file.read()
            
            if filename.endswith('.pdf'):
                return self._extract_from_pdf(content)
            elif filename.endswith('.docx'):
                return self._extract_from_docx(content)
            elif filename.endswith('.txt'):
                return content.decode('utf-8')
            else:
                raise Exception("Unsupported file format")
                
        except Exception as e:
            raise Exception(f"Error extracting text from file: {str(e)}")
    
    def _extract_from_pdf(self, content):
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(content))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    
    def _extract_from_docx(self, content):
        doc = Document(io.BytesIO(content))
        text = []
        for para in doc.paragraphs:
            text.append(para.text)
        return '\n'.join(text)