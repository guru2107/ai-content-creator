"""
AI-Powered Content Creator for Educators
A Flask web application that generates classroom teaching content using AI.

Author: Your Name
Date: 2024
Version: 1.0
"""

from flask import Flask, request, render_template, send_file, jsonify, redirect, url_for, flash, session
import os
from dotenv import load_dotenv
import tempfile
import uuid
from datetime import datetime
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from utils.content_generator import ContentGenerator
from utils.text_extractor import TextExtractor
from utils.ppt_creator import PPTCreator
from models import db, User, ContentHistory

# Load environment variables (utils use env keys)
load_dotenv()

# Flask app setup
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads/'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static/downloads', exist_ok=True)

# Initialize helper utilities
content_gen = ContentGenerator()
extractor = TextExtractor()
ppt_creator = PPTCreator()


@app.route('/')
def landing():
    """
    Landing page - redirect to dashboard if logged in, otherwise show welcome page.
    """
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('landing.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """
    User registration page and handler.
    """
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('register.html')
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return render_template('register.html')
        
        # Create new user
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    User login page and handler.
    """
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        if not username or not password:
            flash('Please provide both username and password.', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember)
            next_page = request.args.get('next')
            return redirect(next_page if next_page else url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """
    Logout current user.
    """
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('landing'))

@app.route('/dashboard')
@login_required
def dashboard():
    """
    Main dashboard for logged-in users.
    """
    # Get user's recent content history
    recent_content = ContentHistory.query.filter_by(user_id=current_user.id).order_by(ContentHistory.created_at.desc()).limit(10).all()
    return render_template('dashboard.html', recent_content=recent_content)

@app.route('/generate', methods=['GET', 'POST'])
def generate():
    if request.method == 'GET':
        return render_template('index.html')
    """
    Generate educational content based on user inputs.
    Accepts topic, URL, or file uploads and generates content accordingly.
    
    Returns:
        JSON response with generated content and optional PowerPoint download link
    """
    try:
        # Extract form data
        output_type = request.form.get('output_type', 'raw')  # 'raw' or 'ppt'
        flow = request.form.get('flow', 'topic')
        topic = request.form.get('topic', '').strip()
        url = request.form.get('url', '').strip()
        file = request.files.get('file')
        slide_count = int(request.form.get('slide_count', 5)) if output_type == 'ppt' else None

        print(f"[INFO] Generate request - Type: {output_type}, Flow: {flow}")

        # Build prompt parts from inputs (supports: topic, url, file or any combination)
        prompt_parts = []

        if topic:
            prompt_parts.append(f"Topic: {topic}")

        if url:
            print(f"[INFO] Extracting content from URL: {url}")
            try:
                url_text = extractor.extract_from_url(url)
                prompt_parts.append(f"Content from URL: {url_text[:1500]}")
            except Exception as e:
                print(f"[WARNING] URL extraction failed: {e}")

        if file and file.filename:
            print(f"[INFO] Extracting content from uploaded file: {file.filename}")
            try:
                file_text = extractor.extract_from_file(file)
                prompt_parts.append(f"Content from file '{file.filename}': {file_text[:1500]}")
            except Exception as e:
                print(f"[WARNING] File extraction failed: {e}")

        # Validate that we have at least one input
        if not prompt_parts:
            return jsonify({'error': 'Please provide at least one input (topic, URL, or file)'}), 400

        # Create optimized prompt
        prompt = " | ".join(prompt_parts)
        print(f"[INFO] Processing input ({len(prompt)} chars)")

        # Generate content with progress tracking
        try:
            start_time = datetime.now()
            generated_content = content_gen.generate(prompt, slide_count)
            generation_time = (datetime.now() - start_time).total_seconds()
            print(f"[INFO] Content generated in {generation_time:.2f} seconds")

            # If PowerPoint output is requested
            if output_type == 'ppt':
                try:
                    # Create PowerPoint and get the saved path
                    output_path = ppt_creator.create(generated_content)
                    
                    # Get the filename from the path
                    filename = os.path.basename(output_path)
                    print(f"[INFO] PowerPoint created: {output_path}")
                    
                    # Return both content and download link with the correct key 'ppt_url'
                    return jsonify({
                        'content': generated_content,
                        'ppt_url': f'/static/downloads/{filename}'  # Changed to ppt_url to match frontend
                    })
                except Exception as e:
                    print(f"[ERROR] PowerPoint creation failed: {e}")
                    return jsonify({'error': 'Failed to create PowerPoint', 'details': str(e)}), 500
            
            # Return raw content only
            return jsonify({'content': generated_content})

        except Exception as e:
            print(f"[ERROR] Generation failed: {e}")
            return jsonify({'error': str(e)}), 500
            
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        return jsonify({
            'error': 'An error occurred while generating content',
            'details': str(e)
        }), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    # Run the Flask application
    print("\n" + "="*60)
    print("🎓 AI-Powered Content Creator for Educators")
    print("="*60)
    print("✅ Server starting...")
    print("🌍 Access the app at: http://127.0.0.1:5000")
    print("="*60 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
