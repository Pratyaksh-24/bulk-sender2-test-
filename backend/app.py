from flask import Flask, render_template, send_from_directory
from flask_cors import CORS
import os
import logging
from backend.database import db
from backend.api.routes import api_bp
from backend.api.auth import auth_bp
from backend.core.services import JobService
from backend.adapters.simulator import SimulatorAdapter
# from backend.adapters.sqs_provider import SQSAdapter 

# Cloud Logging
logging.basicConfig(level=logging.INFO)

def create_app():
    # Helper to find folders relative to this file
    base = os.path.dirname(os.path.abspath(__file__))
    template_dir = os.path.join(base, 'templates')
    static_dir = os.path.join(base, 'static')

    app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
    CORS(app)

    # Config
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'demo-secret-key-change-me')
    # Use Postgres in Prod, SQLite in Dev
    db_url = os.getenv('DATABASE_URL', 'sqlite:///' + os.path.join(base, 'saas.db'))
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    app.config['UPLOAD_FOLDER'] = os.path.join(base, '..', 'uploads') # Go up one level for uploads
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)

    # Dependency Injection
    # In Vercel, this is 'cloud'
    env_mode = os.getenv('DEPLOYMENT_MODE', 'cloud')
    
    # We default to Simulator for the "Safe" SaaS Demo
    adapter = SimulatorAdapter()
    
    job_service = JobService(adapter)
    app.config['JOB_SERVICE'] = job_service

    # Blueprints
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(auth_bp, url_prefix='/api/auth')

    # Frontend Routes
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/dashboard')
    def dashboard():
        return render_template('dashboard.html')

    # Initial DB Create
    with app.app_context():
        try:
            db.create_all()
        except Exception as e:
            logging.error(f"DB Init Failed (might be expected in serverless): {e}")

    return app

# WSGI Entry Point
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=8000)
