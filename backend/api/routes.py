from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
import os
import pandas as pd
from backend.core.auth import require_auth
from backend.database import db

api_bp = Blueprint('api', __name__)

def get_job_service():
    return current_app.config['JOB_SERVICE']

@api_bp.route('/jobs', methods=['GET'])
@require_auth
def list_jobs():
    service = get_job_service()
    jobs = service.get_user_jobs(request.user)
    return jsonify([j.to_dict() for j in jobs])

@api_bp.route('/jobs', methods=['POST'])
@require_auth
def create_job():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    filename = secure_filename(file.filename)
    path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    file.save(path)
    
    # Parse
    try:
        df = pd.read_excel(path)
        count = len(df)
    except:
        return jsonify({'error': 'Invalid Excel'}), 400

    service = get_job_service()
    try:
        job = service.create_job(request.user, filename, count, path)
        return jsonify(job.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 403

@api_bp.route('/jobs/<job_id>/start', methods=['POST'])
@require_auth
def start_job(job_id):
    service = get_job_service()
    try:
        service.start_job(request.user, job_id)
        return jsonify({'status': 'queued'}), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 403

