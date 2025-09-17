"""
Salon Booking System - Flask Backend Application
Main application entry point with database initialization and route registration.
"""

from flask import Flask, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL', 
    'postgresql://username:password@localhost/salon_booking'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
migrate = Migrate(app, db)
CORS(app, origins=['http://localhost:3000'])  # Allow React frontend

# Import models (must be after db initialization)
from app.models import *

# Import routes
from app.routes import booking_routes, member_routes, employee_routes, schedule_routes, report_routes

# Register blueprints
app.register_blueprint(booking_routes.bp, url_prefix='/api/bookings')
app.register_blueprint(member_routes.bp, url_prefix='/api/members')
app.register_blueprint(employee_routes.bp, url_prefix='/api/employees')
app.register_blueprint(schedule_routes.bp, url_prefix='/api/schedule')
app.register_blueprint(report_routes.bp, url_prefix='/api/reports')

@app.route('/api/health')
def health_check():
    """Health check endpoint for monitoring"""
    return jsonify({
        'status': 'healthy',
        'message': 'Salon Booking System API is running'
    })

@app.route('/api')
def api_info():
    """API information endpoint"""
    return jsonify({
        'name': 'Salon Booking System API',
        'version': '1.0.0',
        'endpoints': {
            'bookings': '/api/bookings',
            'members': '/api/members',
            'employees': '/api/employees',
            'schedule': '/api/schedule',
            'reports': '/api/reports'
        }
    })

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Create database tables
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")
    
    # Run the application
    app.run(debug=True, host='0.0.0.0', port=5000)
