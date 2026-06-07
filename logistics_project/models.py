from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

# Ініціалізвція інструмента для роботи з базою даних
db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # Ролі: Admin, Manager, Driver
    full_name = db.Column(db.String(100), nullable=False)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cargo_name = db.Column(db.String(100), nullable=False)
    source = db.Column(db.String(100), nullable=False)       # Звідки
    destination = db.Column(db.String(100), nullable=False)  # Куди
    weight = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Прийнято')    # Прийнято, В дорозі, Доставлено
    driver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True) # Хто везе
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.id'), nullable=True)
    vehicle = db.relationship('Vehicle', backref='orders')
    driver = db.relationship('User', backref='orders')

class Vehicle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    model_name = db.Column(db.String(50), nullable=False)     # Марка вантажівки (напр. Scania R500)
    plate_number = db.Column(db.String(20), unique=True, nullable=False) # Номерний знак (напр. AE 1234 HX)
    capacity = db.Column(db.Float, nullable=False)             # Максимальна вантажопідйомність в тоннах
    status = db.Column(db.String(20), default='Доступний')     # Доступний / В рейсі 