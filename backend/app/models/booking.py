"""
Booking-related database models.
Handles appointment bookings and status management.
"""

from .base import BaseModel, db
from sqlalchemy import CheckConstraint
from datetime import datetime, timedelta

class Booking(BaseModel):
    """
    Booking model for salon appointments.
    Stores booking information, status, and related data.
    """
    __tablename__ = 'bookings'
    
    # Basic information
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    service_id = db.Column(db.Integer, db.ForeignKey('services.id'), nullable=False)
    
    # Appointment details
    appointment_date = db.Column(db.Date, nullable=False, comment='Appointment date')
    appointment_time = db.Column(db.Time, nullable=False, comment='Appointment time')
    duration_minutes = db.Column(db.Integer, nullable=False, comment='Appointment duration in minutes')
    
    # Status and notes
    status = db.Column(db.String(20), default='scheduled', 
                      comment='Booking status (scheduled, confirmed, in_progress, completed, cancelled, no_show)')
    notes = db.Column(db.Text, comment='Special notes or requests')
    
    # Pricing and payment
    total_price = db.Column(db.Numeric(8, 2), nullable=False, comment='Total price for the booking')
    discount_amount = db.Column(db.Numeric(8, 2), default=0, comment='Discount applied')
    final_price = db.Column(db.Numeric(8, 2), nullable=False, comment='Final price after discount')
    
    # Payment information
    payment_method = db.Column(db.String(20), comment='Payment method (cash, card, stored_value, voucher)')
    payment_status = db.Column(db.String(20), default='pending', 
                              comment='Payment status (pending, paid, refunded)')
    paid_at = db.Column(db.DateTime, comment='When payment was completed')
    
    # Timestamps
    confirmed_at = db.Column(db.DateTime, comment='When booking was confirmed')
    started_at = db.Column(db.DateTime, comment='When service started')
    completed_at = db.Column(db.DateTime, comment='When service was completed')
    cancelled_at = db.Column(db.DateTime, comment='When booking was cancelled')
    
    # Cancellation details
    cancellation_reason = db.Column(db.String(255), comment='Reason for cancellation')
    cancellation_fee = db.Column(db.Numeric(8, 2), default=0, comment='Cancellation fee charged')
    
    # Constraints
    __table_args__ = (
        CheckConstraint('total_price >= 0', name='check_total_price_positive'),
        CheckConstraint('discount_amount >= 0', name='check_discount_amount_positive'),
        CheckConstraint('final_price >= 0', name='check_final_price_positive'),
        CheckConstraint('cancellation_fee >= 0', name='check_cancellation_fee_positive'),
        CheckConstraint('duration_minutes > 0', name='check_duration_positive'),
        CheckConstraint("status IN ('scheduled', 'confirmed', 'in_progress', 'completed', 'cancelled', 'no_show')", 
                       name='check_booking_status'),
        CheckConstraint("payment_status IN ('pending', 'paid', 'refunded')", 
                       name='check_payment_status'),
    )
    
    def to_dict(self):
        """Convert booking to dictionary with additional computed fields."""
        data = super().to_dict()
        # Convert Decimal to float for JSON serialization
        for field in ['total_price', 'discount_amount', 'final_price', 'cancellation_fee']:
            if data.get(field) is not None:
                data[field] = float(data[field])
        return data
    
    @property
    def appointment_datetime(self):
        """Get appointment as a datetime object."""
        return datetime.combine(self.appointment_date, self.appointment_time)
    
    @property
    def end_datetime(self):
        """Get appointment end time as a datetime object."""
        return self.appointment_datetime + timedelta(minutes=self.duration_minutes)
    
    def is_confirmed(self):
        """Check if booking is confirmed."""
        return self.status in ['confirmed', 'in_progress', 'completed']
    
    def is_completed(self):
        """Check if booking is completed."""
        return self.status == 'completed'
    
    def is_cancelled(self):
        """Check if booking is cancelled."""
        return self.status in ['cancelled', 'no_show']
    
    def can_be_cancelled(self):
        """Check if booking can be cancelled."""
        if self.is_cancelled():
            return False
        
        # Allow cancellation up to 2 hours before appointment
        now = datetime.now()
        if self.appointment_datetime - now < timedelta(hours=2):
            return False
        
        return True
    
    def confirm(self):
        """Confirm the booking."""
        if self.status != 'scheduled':
            raise ValueError("Only scheduled bookings can be confirmed")
        
        self.status = 'confirmed'
        self.confirmed_at = datetime.now()
        self.save()
        return self
    
    def start_service(self):
        """Mark service as started."""
        if self.status not in ['confirmed', 'in_progress']:
            raise ValueError("Only confirmed bookings can be started")
        
        self.status = 'in_progress'
        self.started_at = datetime.now()
        self.save()
        return self
    
    def complete_service(self):
        """Mark service as completed."""
        if self.status != 'in_progress':
            raise ValueError("Only in-progress bookings can be completed")
        
        self.status = 'completed'
        self.completed_at = datetime.now()
        self.save()
        return self
    
    def cancel(self, reason=None, fee=0):
        """Cancel the booking."""
        if self.is_cancelled():
            raise ValueError("Booking is already cancelled")
        
        if not self.can_be_cancelled():
            raise ValueError("Booking cannot be cancelled at this time")
        
        self.status = 'cancelled'
        self.cancelled_at = datetime.now()
        self.cancellation_reason = reason
        self.cancellation_fee = fee
        self.save()
        return self
    
    def mark_no_show(self):
        """Mark booking as no-show."""
        if self.is_cancelled():
            raise ValueError("Booking is already cancelled")
        
        self.status = 'no_show'
        self.cancelled_at = datetime.now()
        self.cancellation_reason = "No show"
        self.save()
        return self
    
    def calculate_discount(self, discount_percentage=0, discount_amount=0):
        """Calculate and apply discount to booking."""
        if discount_percentage > 0:
            self.discount_amount = self.total_price * (discount_percentage / 100)
        elif discount_amount > 0:
            self.discount_amount = min(discount_amount, self.total_price)
        else:
            self.discount_amount = 0
        
        self.final_price = self.total_price - self.discount_amount
        self.save()
        return self
    
    def __repr__(self):
        return f'<Booking {self.member.name} - {self.service.name} on {self.appointment_date} at {self.appointment_time}>'
