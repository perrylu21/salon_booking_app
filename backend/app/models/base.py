"""
Base database configuration and common model functionality.
"""

from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy instance
# This will be imported by app.py and used throughout the application
db = SQLAlchemy()

class BaseModel(db.Model):
    """
    Base model class with common fields and methods.
    All other models should inherit from this class.
    """
    __abstract__ = True
    
    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), 
                          onupdate=db.func.current_timestamp())
    
    def to_dict(self):
        """
        Convert model instance to dictionary.
        Override in child classes for custom serialization.
        """
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
        }
    
    def save(self):
        """Save the current instance to the database."""
        db.session.add(self)
        db.session.commit()
        return self
    
    def delete(self):
        """Delete the current instance from the database."""
        db.session.delete(self)
        db.session.commit()
        return True
    
    @classmethod
    def get_by_id(cls, id):
        """Get a record by its ID."""
        return cls.query.get(id)
    
    @classmethod
    def get_all(cls):
        """Get all records of this model."""
        return cls.query.all()
