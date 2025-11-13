from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required
from app.models.sales import Sale
from app.models.inventory import Inventory
from app import db

bp = Blueprint('sales', __name__, url_prefix='/sales')

@bp.route('/')
@login_required
def list_sales():
    sales = Sale.query.order_by(Sale.sale_date.desc()).all()
    return render_template('sales/list.html', sales=sales)

@bp.route('/new', methods=['GET', 'POST'])
@login_required
def new_sale():
    if request.method == 'POST':
        try:
            item_id = int(request.form['item_id'])
            quantity = int(request.form['quantity'])
            
            item = Inventory.query.get_or_404(item_id)
            
            if item.quantity < quantity:
                flash(f'Insufficient stock! Only {item.quantity} units available', 'error')
                return redirect(url_for('sales.new_sale'))
            
            sale = Sale(
                item_id=item_id,
                quantity_sold=quantity,
                unit_price=item.selling_price,
                total_price=item.selling_price * quantity
            )
            
            item.quantity -= quantity
            
            db.session.add(sale)
            db.session.commit()
            
            flash('Sale recorded successfully', 'success')
            return redirect(url_for('sales.list_sales'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error recording sale: {str(e)}', 'error')
    
    items = Inventory.query.filter(Inventory.quantity > 0).order_by(Inventory.name).all()
    return render_template('sales/new.html', items=items)

@bp.route('/api/sales')
@login_required
def api_list_sales():
    sales = Sale.query.order_by(Sale.sale_date.desc()).all()
    return jsonify([sale.to_dict() for sale in sales])
