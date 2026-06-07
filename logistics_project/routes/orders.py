from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from models import db, Order, User, Vehicle
from sqlalchemy import func

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/orders')
@login_required
def view_orders():
    # Розподіл доступу: водій бачить лише свої рейси, менеджер — загальний список
    if current_user.role == 'Driver':
        all_orders = Order.query.filter_by(driver_id=current_user.id).all()
        drivers = []
    else:
        all_orders = Order.query.all()
        drivers = User.query.filter_by(role='Driver').all()
    
    # Математичний розрахунок аналітики бізнес-процесів для інформаційної панелі (Dashboard)
    stats = {
        'total': Order.query.count(),
        'in_progress': Order.query.filter_by(status='В дорозі').count(),
        'delivered': Order.query.filter_by(status='Доставлено').count(),
        'total_weight': db.session.query(func.sum(Order.weight)).scalar() or 0
    }
    
    # Отримуємо список усіх вільних машин
    available_vehicles = Vehicle.query.filter_by(status='Доступний').all()

    # ВАЖЛИВО: Передаємо available_vehicles в шаблон як змінну vehicles
    return render_template('orders.html', orders=all_orders, drivers=drivers, stats=stats, vehicles=available_vehicles)

@orders_bp.route('/orders/add', methods=['POST'])
@login_required
def add_order():
    if current_user.role in ['Admin', 'Manager']:
        cargo_name = request.form.get('cargo_name')
        source = request.form.get('source')
        destination = request.form.get('destination')
        weight = float(request.form.get('weight'))
        
        new_order = Order(cargo_name=cargo_name, source=source, destination=destination, weight=weight)
        db.session.add(new_order)
        db.session.commit()
        
    return redirect(url_for('orders.view_orders'))

@orders_bp.route('/assign/<int:order_id>', methods=['POST'])
@login_required
def assign_driver(order_id):
    order = Order.query.get_or_404(order_id)
    driver_id = request.form.get('driver_id')
    vehicle_id = request.form.get('vehicle_id') # Зчитуємо обрану машину
    
    if driver_id and vehicle_id:
        order.driver_id = driver_id
        order.vehicle_id = vehicle_id
        order.status = 'В дорозі' # Змінюємо статус замовлення на активний
        
        # Автоматично відправляємо машину в рейс
        vehicle = Vehicle.query.get(vehicle_id)
        if vehicle:
            vehicle.status = 'В рейсі'
            
        db.session.commit()
    return redirect(url_for('orders.view_orders'))

@orders_bp.route('/orders/status/<int:order_id>/<string:new_status>', methods=['POST'])
@login_required
def update_status(order_id, new_status):
    """ Модуль життєвого циклу замовлення. Дозволяє водію керувати етапами доставки вантажу """
    order = Order.query.get_or_404(order_id)
    
    # Перевірка прав: змінювати статус може тільки той водій, який призначений на це замовлення
    if current_user.role == 'Driver' and order.driver_id == current_user.id:
        if new_status in ['В дорозі', 'Доставлено']:
            order.status = new_status
            
            # Якщо водій завершив рейс ("Доставлено") — автоматично звільняємо його автомобіль
            if new_status == 'Доставлено' and order.vehicle_id:
                vehicle = Vehicle.query.get(order.vehicle_id)
                if vehicle:
                    vehicle.status = 'Доступний'
                    
            db.session.commit()
            
    return redirect(url_for('orders.view_orders'))