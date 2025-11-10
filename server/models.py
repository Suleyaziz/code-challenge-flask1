# server/models.py
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy_serializer import SerializerMixin
from sqlalchemy.orm import validates

# Initialize SQLAlchemy instance for database operations
db = SQLAlchemy()

class Camper(db.Model, SerializerMixin):
    __tablename__ = 'campers'  # Database table name

    # Primary key column - unique identifier for each camper
    id = db.Column(db.Integer, primary_key=True)
    # String column for camper name, cannot be null
    name = db.Column(db.String, nullable=False)
    # Integer column for camper age, cannot be null
    age = db.Column(db.Integer, nullable=False)
    
    # Relationship: One camper can have many signups
    # back_populates creates bidirectional relationship with Signup.camper
    # cascade='all, delete-orphan' means if camper is deleted, all their signups are deleted
    signups = db.relationship('Signup', back_populates='camper', cascade='all, delete-orphan')
    
    # Many-to-many relationship with Activity through signups table
    # secondary='signups' specifies the join table
    # back_populates creates bidirectional relationship with Activity.campers
    activities = db.relationship('Activity', secondary='signups', back_populates='campers')
    
    # Serialization rules to prevent circular references when converting to JSON
    # -signups.camper: exclude camper data from signups to avoid infinite nesting
    # -activities.campers: exclude campers data from activities to avoid infinite nesting
    serialize_rules = ('-signups.camper', '-activities.campers')
    
    # Validation for name field - runs automatically when setting name
    @validates('name')
    def validate_name(self, key, name):
        if not name:  # Check if name is empty or None
            raise ValueError("Name is required")
        return name  # Return valid name
    
    # Validation for age field
    @validates('age')
    def validate_age(self, key, age):
        # Check if age is integer and within valid range
        if not isinstance(age, int) or age < 8 or age > 18:
            raise ValueError("Age must be between 8 and 18")
        return age  # Return valid age
    
    # String representation for debugging
    def __repr__(self):
        return f'<Camper {self.id}: {self.name}>'

class Activity(db.Model, SerializerMixin):
    __tablename__ = 'activities'  # Database table name
    
    # Primary key column
    id = db.Column(db.Integer, primary_key=True)
    # Activity name, cannot be null
    name = db.Column(db.String, nullable=False)
    # Difficulty level (1-5 typically), cannot be null
    difficulty = db.Column(db.Integer, nullable=False)
    
    # Relationship: One activity can have many signups
    # cascade ensures signups are deleted when activity is deleted
    signups = db.relationship('Signup', back_populates='activity', cascade='all, delete-orphan')
    
    # Many-to-many relationship with Campers through signups table
    campers = db.relationship('Camper', secondary='signups', back_populates='activities')
    
    # Serialization rules to prevent circular references
    serialize_rules = ('-signups.activity', '-campers.activities')
    
    def __repr__(self):
        return f'<Activity {self.id}: {self.name}>'

class Signup(db.Model, SerializerMixin):
    __tablename__ = 'signups'  # Join table name
    
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    # Hour of day for the activity (0-23), cannot be null
    time = db.Column(db.Integer, nullable=False)
    # Foreign key linking to camper table
    camper_id = db.Column(db.Integer, db.ForeignKey('campers.id'), nullable=False)
    # Foreign key linking to activity table
    activity_id = db.Column(db.Integer, db.ForeignKey('activities.id'), nullable=False)
    
    # Relationships: Signup belongs to one Camper and one Activity
    camper = db.relationship('Camper', back_populates='signups')
    activity = db.relationship('Activity', back_populates='signups')
    
    # Serialization rules
    serialize_rules = ('-camper.signups', '-activity.signups')
    
    # Validation for time field - must be valid hour (0-23)
    @validates('time')
    def validate_time(self, key, time):
        if not isinstance(time, int) or time < 0 or time > 23:
            raise ValueError("Time must be between 0 and 23")
        return time
    
    def __repr__(self):
        return f'<Signup {self.id}: Camper {self.camper_id} -> Activity {self.activity_id}>'