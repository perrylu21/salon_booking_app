"""
Transaction-related database models.
Handles financial transactions, stored value, and vouchers.
"""

from .base import BaseModel, db
from sqlalchemy import CheckConstraint
from datetime import datetime, timedelta

class Transaction(BaseModel):
    """
    Transaction model for financial records.
    Tracks all money movements including payments, refunds, and stored value changes.
    """
    __tablename__ = 'transactions'
    
    # Basic information
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=True, 
                          comment='Associated booking if applicable')
    
    # Transaction details
    type = db.Column(db.String(30), nullable=False, 
                    comment='Transaction type (payment, refund, stored_value_add, stored_value_deduct, etc.)')
    amount = db.Column(db.Numeric(10, 2), nullable=False, 
                     comment='Transaction amount (positive for income, negative for expense)')
    description = db.Column(db.String(255), nullable=False, comment='Transaction description')
    
    # Payment information
    payment_method = db.Column(db.String(20), comment='Payment method (cash, card, stored_value, voucher)')
    payment_reference = db.Column(db.String(100), comment='Payment reference number or ID')
    
    # Status and processing
    status = db.Column(db.String(20), default='completed', 
                      comment='Transaction status (pending, completed, failed, cancelled)')
    processed_at = db.Column(db.DateTime, default=db.func.current_timestamp(), 
                           comment='When transaction was processed')
    
    # Additional information
    notes = db.Column(db.Text, comment='Additional transaction notes')
    created_by = db.Column(db.String(100), comment='Who created this transaction')
    
    # Constraints
    __table_args__ = (
        CheckConstraint("type IN ('payment', 'refund', 'stored_value_add', 'stored_value_deduct', 'voucher_purchase', 'voucher_use', 'commission', 'adjustment')", 
                       name='check_transaction_type'),
        CheckConstraint("status IN ('pending', 'completed', 'failed', 'cancelled')", 
                       name='check_transaction_status'),
    )
    
    def to_dict(self):
        """Convert transaction to dictionary with additional computed fields."""
        data = super().to_dict()
        # Convert Decimal to float for JSON serialization
        if data.get('amount'):
            data['amount'] = float(data['amount'])
        return data
    
    def is_income(self):
        """Check if this is an income transaction."""
        return self.amount > 0
    
    def is_expense(self):
        """Check if this is an expense transaction."""
        return self.amount < 0
    
    def __repr__(self):
        return f'<Transaction {self.type} ${self.amount} - {self.description}>'

class Voucher(BaseModel):
    """
    Voucher model for service vouchers and gift certificates.
    Handles voucher creation, validation, and redemption.
    """
    __tablename__ = 'vouchers'
    
    # Basic information
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    service_id = db.Column(db.Integer, db.ForeignKey('services.id'), nullable=True, 
                          comment='Specific service if voucher is service-specific')
    
    # Voucher details
    voucher_code = db.Column(db.String(50), unique=True, nullable=False, comment='Unique voucher code')
    voucher_type = db.Column(db.String(20), nullable=False, 
                           comment='Voucher type (service, value, percentage)')
    original_value = db.Column(db.Numeric(8, 2), nullable=False, comment='Original voucher value')
    remaining_value = db.Column(db.Numeric(8, 2), nullable=False, comment='Remaining voucher value')
    
    # Validity period
    issued_date = db.Column(db.Date, default=db.func.current_date(), comment='Date voucher was issued')
    expiry_date = db.Column(db.Date, comment='Voucher expiry date')
    is_active = db.Column(db.Boolean, default=True, comment='Whether voucher is active')
    
    # Usage tracking
    times_used = db.Column(db.Integer, default=0, comment='Number of times voucher has been used')
    max_uses = db.Column(db.Integer, default=1, comment='Maximum number of uses allowed')
    
    # Additional information
    description = db.Column(db.String(255), comment='Voucher description')
    notes = db.Column(db.Text, comment='Additional voucher notes')
    created_by = db.Column(db.String(100), comment='Who created this voucher')
    
    # Constraints
    __table_args__ = (
        CheckConstraint('original_value > 0', name='check_original_value_positive'),
        CheckConstraint('remaining_value >= 0', name='check_remaining_value_non_negative'),
        CheckConstraint('times_used >= 0', name='check_times_used_non_negative'),
        CheckConstraint('max_uses > 0', name='check_max_uses_positive'),
        CheckConstraint("voucher_type IN ('service', 'value', 'percentage')", 
                       name='check_voucher_type'),
    )
    
    def to_dict(self):
        """Convert voucher to dictionary with additional computed fields."""
        data = super().to_dict()
        # Convert Decimal to float for JSON serialization
        for field in ['original_value', 'remaining_value']:
            if data.get(field) is not None:
                data[field] = float(data[field])
        return data
    
    def is_valid(self):
        """Check if voucher is valid for use."""
        if not self.is_active:
            return False
        
        if self.times_used >= self.max_uses:
            return False
        
        if self.remaining_value <= 0:
            return False
        
        if self.expiry_date and self.expiry_date < datetime.now().date():
            return False
        
        return True
    
    def is_expired(self):
        """Check if voucher has expired."""
        if not self.expiry_date:
            return False
        return self.expiry_date < datetime.now().date()
    
    def can_be_used(self, amount=None):
        """Check if voucher can be used for a specific amount."""
        if not self.is_valid():
            return False
        
        if amount is None:
            return True
        
        if self.voucher_type == 'value':
            return self.remaining_value >= amount
        elif self.voucher_type == 'percentage':
            return True  # Percentage vouchers can always be used
        elif self.voucher_type == 'service':
            return True  # Service vouchers are binary (can be used or not)
        
        return False
    
    def use_voucher(self, amount, description="Voucher used"):
        """Use the voucher for a specific amount."""
        if not self.can_be_used(amount):
            raise ValueError("Voucher cannot be used for this amount")
        
        if self.voucher_type == 'value':
            self.remaining_value -= amount
        elif self.voucher_type == 'percentage':
            # For percentage vouchers, we don't reduce remaining value
            pass
        elif self.voucher_type == 'service':
            # For service vouchers, we mark as fully used
            self.remaining_value = 0
        
        self.times_used += 1
        
        # Create transaction record
        transaction = Transaction(
            member_id=self.member_id,
            type='voucher_use',
            amount=-amount,
            description=f"{description} (Voucher: {self.voucher_code})"
        )
        transaction.save()
        
        self.save()
        return self
    
    def extend_expiry(self, new_expiry_date):
        """Extend voucher expiry date."""
        if self.is_expired():
            raise ValueError("Cannot extend expired voucher")
        
        self.expiry_date = new_expiry_date
        self.save()
        return self
    
    def deactivate(self, reason="Voucher deactivated"):
        """Deactivate the voucher."""
        self.is_active = False
        self.notes = f"{self.notes}\n{reason}" if self.notes else reason
        self.save()
        return self
    
    def __repr__(self):
        return f'<Voucher {self.voucher_code} - ${self.remaining_value} remaining>'
