"""
Schedule-related database models.
Handles employee scheduling and shift management.
"""

from .base import BaseModel, db
from sqlalchemy import CheckConstraint
from datetime import time

class Schedule(BaseModel):
    """
    Schedule model for employee shifts.
    Stores employee work schedules and availability.
    """
    __tablename__ = 'schedules'
    
    # Basic information
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    
    # Schedule details
    day_of_week = db.Column(db.String(10), nullable=False, 
                           comment='Day of week (Monday, Tuesday, etc.)')
    start_time = db.Column(db.Time, nullable=False, comment='Shift start time')
    end_time = db.Column(db.Time, nullable=False, comment='Shift end time')
    
    # Schedule period
    week_start_date = db.Column(db.Date, nullable=False, 
                               comment='Start date of the week this schedule applies to')
    week_end_date = db.Column(db.Date, nullable=False, 
                             comment='End date of the week this schedule applies to')
    
    # Status and notes
    is_active = db.Column(db.Boolean, default=True, comment='Whether this schedule is active')
    notes = db.Column(db.Text, comment='Additional notes about this shift')
    
    # Break information
    break_duration_minutes = db.Column(db.Integer, default=0, 
                                     comment='Break duration in minutes')
    break_start_time = db.Column(db.Time, comment='Break start time')
    
    # Constraints
    __table_args__ = (
        CheckConstraint('end_time > start_time', name='check_end_time_after_start'),
        CheckConstraint('break_duration_minutes >= 0', name='check_break_duration_positive'),
        CheckConstraint("day_of_week IN ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday')", 
                       name='check_day_of_week'),
    )
    
    def to_dict(self):
        """Convert schedule to dictionary with additional computed fields."""
        data = super().to_dict()
        return data
    
    @property
    def total_hours(self):
        """Calculate total working hours for this shift."""
        start = self.start_time
        end = self.end_time
        
        # Handle overnight shifts
        if end < start:
            # Shift crosses midnight
            total_minutes = (24 * 60) - (start.hour * 60 + start.minute) + (end.hour * 60 + end.minute)
        else:
            total_minutes = (end.hour * 60 + end.minute) - (start.hour * 60 + start.minute)
        
        # Subtract break time
        total_minutes -= self.break_duration_minutes
        
        return total_minutes / 60.0
    
    @property
    def working_hours(self):
        """Get working hours excluding breaks."""
        return self.total_hours
    
    def is_time_in_shift(self, check_time):
        """Check if a given time falls within this shift."""
        if not self.is_active:
            return False
        
        start = self.start_time
        end = self.end_time
        
        # Handle overnight shifts
        if end < start:
            # Shift crosses midnight
            return check_time >= start or check_time <= end
        else:
            return start <= check_time <= end
    
    def get_break_times(self):
        """Get break start and end times."""
        if not self.break_start_time or self.break_duration_minutes == 0:
            return None, None
        
        break_start = self.break_start_time
        break_end = time(
            (break_start.hour * 60 + break_start.minute + self.break_duration_minutes) // 60 % 24,
            (break_start.hour * 60 + break_start.minute + self.break_duration_minutes) % 60
        )
        
        return break_start, break_end
    
    def is_break_time(self, check_time):
        """Check if a given time falls within break time."""
        if not self.break_start_time or self.break_duration_minutes == 0:
            return False
        
        break_start, break_end = self.get_break_times()
        if not break_start or not break_end:
            return False
        
        # Handle break crossing midnight
        if break_end < break_start:
            return check_time >= break_start or check_time <= break_end
        else:
            return break_start <= check_time <= break_end
    
    def is_available_at_time(self, check_time):
        """Check if employee is available at a specific time."""
        if not self.is_active:
            return False
        
        # Check if time is within shift hours
        if not self.is_time_in_shift(check_time):
            return False
        
        # Check if time is not during break
        if self.is_break_time(check_time):
            return False
        
        return True
    
    def __repr__(self):
        return f'<Schedule {self.employee.name} - {self.day_of_week} {self.start_time}-{self.end_time}>'
