# 🤖 AI-Powered Content Creator for Educators

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/flask-3.1.2-lightgrey.svg)](https://flask.palletsprojects.com/)

A modern Flask web application that leverages Google's Gemini AI to generate engaging educational content and PowerPoint presentations from topics, URLs, or uploaded files. Perfect for teachers looking to create lesson plans and teaching materials quickly.

## ✨ Features

- **AI-Powered Content Generation**: Uses Google's Gemini 2.5 Pro model to create comprehensive lesson outlines
- **Multiple Input Sources**: Generate content from topics, URLs, or uploaded files (PDF, DOCX, TXT)
- **PowerPoint Creation**: Automatically convert generated content into professional PowerPoint presentations with images
- **User Authentication**: Secure login and registration system with Flask-Login
- **Content History**: Track and manage your generated content
- **Responsive Design**: Modern, mobile-friendly interface with smooth animations
- **File Upload Support**: Extract text from various document formats

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Google Gemini API key (get one from [Google AI Studio](https://makersuite.google.com/app/apikey))
- Unsplash API key (optional, for image generation in PPTs)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/guru2107/ai-content-creator.git
   cd ai-content-creator
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY and optionally UNSPLASH_ACCESS_KEY
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Open your browser**
   Navigate to `http://127.0.0.1:5000`

## 📖 Usage

1. **Register/Login**: Create an account or sign in
2. **Choose Input Method**:
   - **Topic Only**: Enter a subject (e.g., "Photosynthesis")
   - **URL Only**: Provide a webpage URL
   - **File Upload**: Upload PDF, DOCX, or TXT files
   - **Combo**: Combine topic, URL, and file
3. **Select Output**: Choose between raw text or PowerPoint presentation
4. **Generate**: Click "Generate Content" and wait for AI magic!
5. **Download**: If PPT selected, download your presentation with embedded images

## 🛠️ Project Structure

```
ai-content-creator/
├── app.py                 # Main Flask application
├── models.py              # Database models (User, ContentHistory)
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore rules
├── LICENSE               # MIT License
├── static/               # Static assets
│   ├── css/
│   │   └── style.css     # Main stylesheet
│   └── js/
│       └── script.js     # Frontend JavaScript
├── templates/            # HTML templates
│   ├── landing.html      # Welcome page
│   ├── login.html        # Login form
│   ├── register.html     # Registration form
│   ├── dashboard.html    # Main dashboard
│   └── index.html        # Content generation form
└── utils/                # Utility modules
    ├── content_generator.py  # AI content generation
    ├── ppt_creator.py        # PowerPoint creation
    └── text_extractor.py     # File/URL text extraction
```

## 🔧 Configuration

### Environment Variables

- `GEMINI_API_KEY`: Your Google Gemini API key (required)
- `UNSPLASH_ACCESS_KEY`: Unsplash API key for image generation (optional)
- `SECRET_KEY`: Flask secret key (auto-generated if not set)
- `FLASK_ENV`: Set to 'production' for deployment

### Database

The app uses SQLite by default. The database file (`users.db`) is created automatically in the `instance/` directory.

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google Gemini AI**: For powering the content generation
- **Flask**: The web framework that makes it all possible
- **python-pptx**: For PowerPoint creation capabilities
- **Beautiful Soup**: For web scraping and text extraction
- **Unsplash**: For providing high-quality images

## 📞 Support

If you encounter any issues or have questions:

1. Check the [Issues](https://github.com/guru2107/ai-content-creator/issues) page
2. Create a new issue with detailed information
3. Contact the maintainers

---

**Made with ❤️ for educators worldwide**
