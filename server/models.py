from flask_sqlalchemy import SQLAlchemy
from sqlalchemy_serializer import SerializerMixin
from sqlalchemy.orm import validates

db=SQLAlchemy()

class Camper(db.Model,SerializerMixin):
    __tablename__='campers'

    id= db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String,nullable=False)
    age= db.Column(db.Integer,nullable=False)
    #relationships

    signups= db.relationship('Signup', back_populates='camper',cascade='all, delete-orphan')
    activities= db.relationships('Activity',secondary='signups',back_populates='campers')