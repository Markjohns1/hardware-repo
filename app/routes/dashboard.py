from flask import Blueprint, render_template
from flask_login import login_required
from app.models.inventory import Inventory
from app.models.sales import Sale
from app import db
from sqlalchemy import func, desc

bp = Blueprint('dashboard', __name__)

@bp.route('/dashboard')
@login_required
def index():
    total_items = Inventory.query.count()
    low_stock_items = Inventory.query.filter(Inventory.quantity <= 5).count()
    total_sales = db.session.query(func.sum(Sale.total_price)).scalar() or 0
    total_transactions = Sale.query.count()
    
    best_sellers = db.session.query(
        Inventory.name,
        func.sum(Sale.quantity_sold).label('total_sold'),
        func.sum(Sale.total_price).label('revenue')
    ).join(Sale).group_by(Inventory.id).order_by(desc('total_sold')).limit(5).all()
    
    recent_sales = Sale.query.order_by(Sale.sale_date.desc()).limit(5).all()
    low_stock_alerts = Inventory.query.filter(Inventory.quantity <= 5).all()
    
    return render_template('dashboard.html',
                         total_items=total_items,
                         low_stock_items=low_stock_items,
                         total_sales=total_sales,
                         total_transactions=total_transactions,
                         best_sellers=best_sellers,
                         recent_sales=recent_sales,
                         low_stock_alerts=low_stock_alerts)
