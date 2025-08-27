from flask import Flask
import json

def from_json(value):
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        return []
import os
import uuid
from werkzeug.utils import secure_filename

def save_file(file, upload_folder):
    """Save uploaded file and return the file path"""
    if file and allowed_file(file.filename):
        # Generate a unique filename to prevent conflicts
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        file_path = os.path.join(upload_folder, unique_filename)
        
        # Create directory if it doesn't exist
        os.makedirs(upload_folder, exist_ok=True)
        
        # Save the file
        file.save(file_path)
        return file_path
    return None

def allowed_file(filename):
    """Check if the file has an allowed extension"""
    ALLOWED_EXTENSIONS = {'py', 'ipynb', 'r', 'rmd', 'html', 'js', 'css', 'json', 'csv', 'txt', 'md'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS