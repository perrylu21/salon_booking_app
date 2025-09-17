"""
Service-related database models.
Handles salon services, pricing, and categories.
"""

from .base import BaseModel, db
from sqlalchemy import CheckConstraint

class Service(BaseModel):
    """
    Service model for salon services.
    Stores service information, pricing, and duration.
    """
    __tablename__ = 'services'
    
    # Basic information
    name = db.Column(db.String(100), nullable=False, comment='Service name')
    description = db.Column(db.Text, comment='Service description')
    category = db.Column(db.String(50), nullable=False, comment='Service category (e.g., Hair, Nails, Beauty)')
    
    # Pricing and duration
    price = db.Column(db.Numeric(8, 2), nullable=False, comment='Service price')
    duration_minutes = db.Column(db.Integer, nullable=False, comment='Service duration in minutes')
    
    # Service details
    is_active = db.Column(db.Boolean, default=True, comment='Whether service is available')
    requires_consultation = db.Column(db.Boolean, default=False, comment='Whether service requires consultation')
    max_participants = db.Column(db.Integer, default=1, comment='Maximum number of participants')
    
    # Requirements and restrictions
    required_skills = db.Column(db.Text, comment='Required employee skills (JSON string)')
    age_restriction = db.Column(db.Integer, comment='Minimum age requirement')
    gender_restriction = db.Column(db.String(20), comment='Gender restriction (Male/Female/None)')
    
    # Additional information
    preparation_notes = db.Column(db.Text, comment='Preparation instructions for customers')
    aftercare_notes = db.Column(db.Text, comment='Aftercare instructions for customers')
    image_url = db.Column(db.String(255), comment='Service image URL')
    
    # Relationships
    bookings = db.relationship('Booking', backref='service', lazy=True)
    
    # Constraints
    __table_args__ = (
        CheckConstraint('price >= 0', name='check_price_positive'),
        CheckConstraint('duration_minutes > 0', name='check_duration_positive'),
        CheckConstraint('max_participants > 0', name='check_max_participants_positive'),
    )
    
    def to_dict(self):
        """Convert service to dictionary with additional computed fields."""
        data = super().to_dict()
        # Convert Decimal to float for JSON serialization
        if data.get('price'):
            data['price'] = float(data['price'])
        return data
    
    def get_required_skills_list(self):
        """Get required skills as a Python list."""
        if not self.required_skills:
            return []
        try:
            import json
            return json.loads(self.required_skills)
        except (json.JSONDecodeError, TypeError):
            return []
    
    def set_required_skills_list(self, skills_list):
        """Set required skills from a Python list."""
        import json
        self.required_skills = json.dumps(skills_list) if skills_list else None
    
    def get_duration_hours(self):
        """Get duration in hours as a float."""
        return self.duration_minutes / 60.0
    
    def is_available_for_employee(self, employee):
        """Check if service is available for a specific employee."""
        if not self.is_active:
            return False
        
        if not employee.is_active or not employee.is_available:
            return False
        
        # Check if employee has required skills
        required_skills = self.get_required_skills_list()
        if required_skills:
            employee_skills = employee.get_skills_list()
            if not any(skill in employee_skills for skill in required_skills):
                return False
        
        return True
    
    def __repr__(self):
        return f'<Service {self.name} (${self.price})>'
