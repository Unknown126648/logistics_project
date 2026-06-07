from flask import Blueprint, render_template
from flask_login import login_required
from models import Vehicle

fleet_bp = Blueprint('fleet', __name__)

@fleet_bp.route('/fleet')
@login_required
def view_fleet():
    """ Відображення списку технічних засобів компанії """
    all_vehicles = Vehicle.query.all()
    return render_template('fleet.html', vehicles=all_vehicles)