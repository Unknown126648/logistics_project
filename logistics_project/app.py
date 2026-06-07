from flask import Flask, render_template
from flask_login import LoginManager
from models import db, User, Vehicle
from routes.auth import auth_bp
from routes.orders import orders_bp
from routes.fleet import fleet_bp
from werkzeug.security import generate_password_hash

app = Flask(__name__)
# Секретний ключ потрібен для безпеки сесій та паролів
app.config['SECRET_KEY'] = 'super-secret-key-for-logistics'
# Вказуємо, що база даних буде знаходитися у файлі database.db
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Зв'язуємо базу даних з нашим додатком
db.init_app(app)

# Налаштовуємо систему входу користувачів
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    """ Головна сторінка інформаційної системи компанії (Landing Page) """
    return render_template('index.html')

@app.route('/about')
def about():
    """ Сторінка з презентацією та інформацією про компанію """
    return render_template('about.html')

# Автоматичне створення розширеної БД із реальним штатом водіїв
with app.app_context():
    db.create_all()
    
    if not User.query.filter_by(username='admin').first():
        # Створення адміністратора та менеджера з ПІБ
        admin_user = User(username='admin', password=generate_password_hash('123'), role='Admin', full_name='Дмитренко О. В. (Адмін)')
        manager_user = User(username='manager', password=generate_password_hash('123'), role='Manager', full_name='Петренко М. І. (Менеджер)')
        
        # Створення штату з 6 професійних водіїв для логістичної компанії
        drivers = [
            User(username='kovalenko', password=generate_password_hash('123'), role='Driver', full_name='Олександр Коваленко'),
            User(username='shevchenko', password=generate_password_hash('123'), role='Driver', full_name='Дмитро Шевченко'),
            User(username='bondarenko', password=generate_password_hash('123'), role='Driver', full_name='Андрій Бондаренко'),
            User(username='tkachenko', password=generate_password_hash('123'), role='Driver', full_name='Сергій Ткаченко'),
            User(username='kravchenko', password=generate_password_hash('123'), role='Driver', full_name='Роман Кравченко'),
            User(username='kozak', password=generate_password_hash('123'), role='Driver', full_name='Олексій Козак')
        ]
        # Автоматичне формування власного автопарку компанії
        fleet = [
            Vehicle(model_name='Scania R500', plate_number='AE 1234 HX', capacity=22.0, status='Доступний'),
            Vehicle(model_name='Volvo FH16', plate_number='AE 5678 AX', capacity=24.5, status='Доступний'),
            Vehicle(model_name='MAN TGX', plate_number='AE 9012 EX', capacity=20.0, status='Доступний'),
            Vehicle(model_name='DAF XF 105', plate_number='AE 3456 CX', capacity=21.0, status='Доступний'),
            Vehicle(model_name='Mercedes-Benz Actros', plate_number='AE 7890 TX', capacity=23.0, status='Доступний')
        ]
        
        db.session.add(admin_user)
        db.session.add(manager_user)
        db.session.add_all(drivers)
        db.session.add_all(fleet)
        db.session.commit()

app.register_blueprint(auth_bp)
app.register_blueprint(orders_bp)
app.register_blueprint(fleet_bp)

if __name__ == '__main__':
    app.run(debug=True)
