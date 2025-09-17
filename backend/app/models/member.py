"""
Member-related database models.
Handles customer information, membership levels, and tagging system.
"""

from .base import BaseModel, db
from sqlalchemy import CheckConstraint

class Member(BaseModel):
    """
    Customer/Member model for the salon booking system.
    Stores customer information, membership details, and wallet balances.
    """
    __tablename__ = 'members'
    
    # Basic information
    name = db.Column(db.String(100), nullable=False, comment='Customer full name')
    phone = db.Column(db.String(20), unique=True, nullable=False, comment='Primary phone number')
    email = db.Column(db.String(120), unique=True, comment='Email address')
    birthday = db.Column(db.Date, comment='Date of birth for birthday campaigns')
    gender = db.Column(db.String(10), comment='Gender (Male/Female/Other)')
    
    # Membership details
    membership_level = db.Column(db.String(20), default='Bronze', 
                               comment='Membership tier (Bronze/Silver/Gold/Platinum)')
    join_date = db.Column(db.Date, default=db.func.current_date(), 
                         comment='Date when customer joined')
    total_spent = db.Column(db.Numeric(10, 2), default=0, 
                           comment='Total amount spent by customer')
    
    # Wallet system
    stored_value = db.Column(db.Numeric(10, 2), default=0, 
                           comment='Stored value balance in customer wallet')
    loyalty_points = db.Column(db.Integer, default=0, 
                             comment='Loyalty points earned')
    
    # Status and preferences
    is_active = db.Column(db.Boolean, default=True, comment='Whether customer is active')
    notes = db.Column(db.Text, comment='Additional notes about the customer')
    
    # Relationships
    bookings = db.relationship('Booking', backref='member', lazy=True, cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='member', lazy=True, cascade='all, delete-orphan')
    vouchers = db.relationship('Voucher', backref='member', lazy=True, cascade='all, delete-orphan')
    member_tags = db.relationship('MemberTag', backref='member', lazy=True, cascade='all, delete-orphan')
    
    # Constraints
    __table_args__ = (
        CheckConstraint('stored_value >= 0', name='check_stored_value_positive'),
        CheckConstraint('loyalty_points >= 0', name='check_loyalty_points_positive'),
        CheckConstraint('total_spent >= 0', name='check_total_spent_positive'),
        CheckConstraint("membership_level IN ('Bronze', 'Silver', 'Gold', 'Platinum')", 
                       name='check_membership_level'),
    )
    
    def to_dict(self):
        """Convert member to dictionary with additional computed fields."""
        data = super().to_dict()
        # Convert Decimal to float for JSON serialization
        if data.get('stored_value'):
            data['stored_value'] = float(data['stored_value'])
        if data.get('total_spent'):
            data['total_spent'] = float(data['total_spent'])
        return data
    
    def add_stored_value(self, amount, description="Stored value added"):
        """Add stored value to member's wallet."""
        if amount <= 0:
            raise ValueError("Amount must be positive")
        
        self.stored_value += amount
        
        # Create transaction record
        transaction = Transaction(
            member_id=self.id,
            type='stored_value_add',
            amount=amount,
            description=description
        )
        transaction.save()
        
        self.save()
        return self
    
    def deduct_stored_value(self, amount, description="Stored value used"):
        """Deduct stored value from member's wallet."""
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if self.stored_value < amount:
            raise ValueError("Insufficient stored value")
        
        self.stored_value -= amount
        
        # Create transaction record
        transaction = Transaction(
            member_id=self.id,
            type='stored_value_deduct',
            amount=-amount,
            description=description
        )
        transaction.save()
        
        self.save()
        return self
    
    def add_loyalty_points(self, points, description="Loyalty points earned"):
        """Add loyalty points to member's account."""
        if points <= 0:
            raise ValueError("Points must be positive")
        
        self.loyalty_points += points
        self.save()
        return self
    
    def __repr__(self):
        return f'<Member {self.name} ({self.phone})>'

class Tag(BaseModel):
    """
    Tag model for customer segmentation and marketing campaigns.
    """
    __tablename__ = 'tags'
    
    name = db.Column(db.String(50), unique=True, nullable=False, comment='Tag name')
    description = db.Column(db.Text, comment='Tag description')
    color = db.Column(db.String(7), default='#3B82F6', comment='Tag color for UI display')
    is_active = db.Column(db.Boolean, default=True, comment='Whether tag is active')
    
    # Relationships
    member_tags = db.relationship('MemberTag', backref='tag', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Tag {self.name}>'

class MemberTag(BaseModel):
    """
    Many-to-many relationship between members and tags.
    """
    __tablename__ = 'member_tags'
    
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    tag_id = db.Column(db.Integer, db.ForeignKey('tags.id'), nullable=False)
    assigned_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    assigned_by = db.Column(db.String(100), comment='Who assigned this tag')
    
    # Ensure unique member-tag combinations
    __table_args__ = (
        db.UniqueConstraint('member_id', 'tag_id', name='unique_member_tag'),
    )
    
    def __repr__(self):
        return f'<MemberTag member_id={self.member_id} tag_id={self.tag_id}>'
