# server/app.py
#!/usr/bin/env python3  # Shebang line for Unix systems

# Import Flask components for web framework functionality
from flask import Flask, request, make_response, jsonify
# Import Migrate for database migrations
from flask_migrate import Migrate
# Import all database models
from models import db, Camper, Activity, Signup

# Create Flask application instance
app = Flask(__name__)
# Configure database URI - using SQLite database file
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
# Disable modification tracking to save memory
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# Make JSON responses compact (not pretty-printed)
app.json.compact = False

# Initialize database migration system with app and database
migrate = Migrate(app, db)
# Connect database to Flask application
db.init_app(app)

# Root route - basic homepage
@app.route('/')
def index():
    return '<h1>Camping Trip API</h1>'

# GET /campers - Retrieve all campers
@app.route('/campers', methods=['GET'])
def get_campers():
    # Query all camper records from database
    campers = Camper.query.all()
    # Convert each camper to dictionary, excluding signups and activities to prevent over-fetching
    # Return as JSON with 200 OK status
    return jsonify([camper.to_dict(rules=('-signups', '-activities')) for camper in campers]), 200

# GET /campers/:id - Retrieve specific camper with their signups
@app.route('/campers/<int:id>', methods=['GET'])
def get_camper(id):
    # Find camper by primary key (id)
    camper = Camper.query.get(id)
    if camper:  # If camper exists
        # Return full camper data including relationships
        return jsonify(camper.to_dict()), 200
    # If camper not found, return error with 404 status
    return jsonify({"error": "Camper not found"}), 404

# POST /campers - Create new camper
@app.route('/campers', methods=['POST'])
def create_camper():
    # Get JSON data from request body
    data = request.get_json()
    try:
        # Create new Camper instance with provided data
        camper = Camper(
            name=data.get('name'),  # Use .get() to safely access dictionary
            age=data.get('age')
        )
        # Add new camper to database session
        db.session.add(camper)
        # Commit transaction to save to database
        db.session.commit()
        # Return created camper data with 201 Created status
        return jsonify(camper.to_dict(rules=('-signups', '-activities'))), 201
    except Exception as e:  # Catch any validation or database errors
        # Rollback transaction to maintain database consistency
        db.session.rollback()
        # Return validation errors with 400 Bad Request status
        return jsonify({"errors": [str(e)]}), 400

# PATCH /campers/:id - Update existing camper
@app.route('/campers/<int:id>', methods=['PATCH'])
def update_camper(id):
    # Find camper by primary key
    camper = Camper.query.get(id)
    if not camper:  # If camper doesn't exist
        return jsonify({"error": "Camper not found"}), 404
    
    # Get update data from request
    data = request.get_json()
    try:
        # Update name if provided in request
        if 'name' in data:
            camper.name = data['name']
        # Update age if provided in request
        if 'age' in data:
            camper.age = data['age']
        
        # Commit changes to database
        db.session.commit()
        # Return updated camper data with 202 Accepted status
        return jsonify(camper.to_dict(rules=('-signups', '-activities'))), 202
    except Exception as e:  # Catch validation errors
        db.session.rollback()
        return jsonify({"errors": [str(e)]}), 400

# GET /activities - Retrieve all activities
@app.route('/activities', methods=['GET'])
def get_activities():
    # Query all activity records
    activities = Activity.query.all()
    # Return activities as JSON array
    return jsonify([activity.to_dict() for activity in activities]), 200

# DELETE /activities/:id - Delete activity and its signups (cascade)
@app.route('/activities/<int:id>', methods=['DELETE'])
def delete_activity(id):
    # Find activity by primary key
    activity = Activity.query.get(id)
    if not activity:  # If activity doesn't exist
        return jsonify({"error": "Activity not found"}), 404
    
    # Delete activity from database (signups are automatically deleted due to cascade)
    db.session.delete(activity)
    # Commit the deletion
    db.session.commit()
    # Return empty response with 204 No Content status
    return '', 204

# POST /signups - Create new signup (camper registration for activity)
@app.route('/signups', methods=['POST'])
def create_signup():
    # Get signup data from request
    data = request.get_json()
    try:
        # Create new Signup instance
        signup = Signup(
            time=data.get('time'),  # Activity time
            camper_id=data.get('camper_id'),  # Which camper
            activity_id=data.get('activity_id')  # Which activity
        )
        # Add to database session
        db.session.add(signup)
        # Commit to database
        db.session.commit()
        
        # Return full signup data including nested camper and activity info
        return jsonify(signup.to_dict()), 201
    except Exception as e:  # Catch validation errors
        db.session.rollback()
        return jsonify({"errors": [str(e)]}), 400

# Application entry point - only runs when script is executed directly
if __name__ == '__main__':
    # Start Flask development server on port 5555 with debug mode enabled
    app.run(port=5555, debug=True)