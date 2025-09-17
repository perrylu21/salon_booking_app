"""
Employee-related database models.
Handles staff information and scheduling.
"""

from .base import BaseModel, db
from sqlalchemy import CheckConstraint

class Employee(BaseModel):
    """
    Employee model for salon staff.
    Stores employee information, roles, and availability.
    """
    __tablename__ = 'employees'
    
    # Basic information
    name = db.Column(db.String(100), nullable=False, comment='Employee full name')
    phone = db.Column(db.String(20), unique=True, nullable=False, comment='Primary phone number')
    email = db.Column(db.String(120), unique=True, comment='Email address')
    employee_id = db.Column(db.String(20), unique=True, nullable=False, comment='Employee ID number')
    
    # Role and position
    role = db.Column(db.String(50), nullable=False, comment='Job role (e.g., Senior Stylist, Assistant)')
    department = db.Column(db.String(50), comment='Department (e.g., Hair, Nails, Beauty)')
    hire_date = db.Column(db.Date, nullable=False, comment='Date of hire')
    
    # Work details
    hourly_rate = db.Column(db.Numeric(8, 2), comment='Hourly wage rate')
    commission_rate = db.Column(db.Numeric(5, 4), comment='Commission rate (0.0-1.0)')
    max_hours_per_week = db.Column(db.Integer, default=40, comment='Maximum hours per week')
    
    # Status and availability
    is_active = db.Column(db.Boolean, default=True, comment='Whether employee is active')
    is_available = db.Column(db.Boolean, default=True, comment='Whether employee is available for scheduling')
    
    # Work schedule preferences
    preferred_start_time = db.Column(db.Time, comment='Preferred start time')
    preferred_end_time = db.Column(db.Time, comment='Preferred end time')
    days_off = db.Column(db.String(20), comment='Comma-separated days off (e.g., "Sunday,Monday")')
    
    # Additional information
    skills = db.Column(db.Text, comment='Skills and specializations (JSON string)')
    notes = db.Column(db.Text, comment='Additional notes about the employee')
    
    # Relationships
    bookings = db.relationship('Booking', backref='employee', lazy=True)
    schedules = db.relationship('Schedule', backref='employee', lazy=True, cascade='all, delete-orphan')
    
    # Constraints
    __table_args__ = (
        CheckConstraint('hourly_rate >= 0', name='check_hourly_rate_positive'),
        CheckConstraint('commission_rate >= 0 AND commission_rate <= 1', name='check_commission_rate_range'),
        CheckConstraint('max_hours_per_week > 0', name='check_max_hours_positive'),
    )
    
    def to_dict(self):
        """Convert employee to dictionary with additional computed fields."""
        data = super().to_dict()
        # Convert Decimal to float for JSON serialization
        if data.get('hourly_rate'):
            data['hourly_rate'] = float(data['hourly_rate'])
        if data.get('commission_rate'):
            data['commission_rate'] = float(data['commission_rate'])
        return data
    
    def get_skills_list(self):
        """Get skills as a Python list."""
        if not self.skills:
            return []
        try:
            import json
            return json.loads(self.skills)
        except (json.JSONDecodeError, TypeError):
            return []
    
    def set_skills_list(self, skills_list):
        """Set skills from a Python list."""
        import json
        self.skills = json.dumps(skills_list) if skills_list else None
    
    def get_days_off_list(self):
        """Get days off as a Python list."""
        if not self.days_off:
            return []
        return [day.strip() for day in self.days_off.split(',') if day.strip()]
    
    def set_days_off_list(self, days_list):
        """Set days off from a Python list."""
        self.days_off = ','.join(days_list) if days_list else None
    
    def is_available_on_day(self, day_of_week):
        """Check if employee is available on a specific day of the week."""
        if not self.is_active or not self.is_available:
            return False
        
        days_off = self.get_days_off_list()
        return day_of_week not in days_off
    
    def __repr__(self):
        return f'<Employee {self.name} ({self.role})>'
