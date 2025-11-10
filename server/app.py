# server/app.py
#!/usr/bin/env python3

from flask import Flask, request, make_response, jsonify
from flask_migrate import Migrate

from models import db, Camper, Activity, Signup

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.json.compact = False

migrate = Migrate(app, db)
db.init_app(app)

# Remove Api for now to simplify
# api = Api(app)

@app.route('/')
def index():
    return '<h1>Camping Trip API</h1>'

# Add your routes here (we'll add Flask-RESTful later)

if __name__ == '__main__':
    app.run(port=5555, debug=True)