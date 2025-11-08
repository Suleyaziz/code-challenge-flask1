from flask_sqlalchemy import SQLAlchemy
from sqlalchemy_serializer import SerializerMixin

db=SQLAlchemy()

class Camper(db.Model,SerializerMixin):
    __tablename__='campers'

    id= db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String,nullable=False)
    age= db.Column(db.Integer,nullable=False)