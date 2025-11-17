from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required
from app.models.inventory import Inventory
from app.models.category import Category
from app import db

bp = Blueprint('inventory', __name__, url_prefix='/inventory')

@bp.route('/')
@login_required
def list_items():
    items = Inventory.query.order_by(Inventory.name).all()
    return render_template('inventory/list.html', items=items)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_item():
    if request.method == 'POST':
        try:
            item = Inventory(
                name=request.form['name'],
                category=request.form['category'],
                buying_price=float(request.form['buying_price']),
                selling_price=float(request.form['selling_price']),
                quantity=int(request.form['quantity'])
            )
            db.session.add(item)
            db.session.commit()
            flash('Item added successfully', 'success')
            return redirect(url_for('inventory.list_items'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding item: {str(e)}', 'error')
    
    categories = Category.query.order_by(Category.name).all()
    return render_template('inventory/add.html', categories=categories)

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_item(id):
    item = Inventory.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            item.name = request.form['name']
            item.category = request.form['category']
            item.buying_price = float(request.form['buying_price'])
            item.selling_price = float(request.form['selling_price'])
            item.quantity = int(request.form['quantity'])
            db.session.commit()
            flash('Item updated successfully', 'success')
            return redirect(url_for('inventory.list_items'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating item: {str(e)}', 'error')
    
    categories = Category.query.order_by(Category.name).all()
    return render_template('inventory/edit.html', item=item, categories=categories)

@bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_item(id):
    try:
        item = Inventory.query.get_or_404(id)
        db.session.delete(item)
        db.session.commit()
        flash('Item deleted successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting item: {str(e)}', 'error')
    
    return redirect(url_for('inventory.list_items'))

@bp.route('/api/items')
@login_required
def api_list_items():
    items = Inventory.query.all()
    return jsonify([item.to_dict() for item in items])

@bp.route('/api/item/<int:id>')
@login_required
def api_get_item(id):
    item = Inventory.query.get_or_404(id)
    return jsonify(item.to_dict())
