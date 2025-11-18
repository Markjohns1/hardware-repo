from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required
from app.models.sales import Sale
from app.models.inventory import Inventory
from app.models.category import Category
from app import db

bp = Blueprint('sales', __name__, url_prefix='/sales')

@bp.route('/')
@login_required
def list_sales():
    """Redirect to category view - main sales display"""
    return redirect(url_for('sales.sales_by_category'))

@bp.route('/new', methods=['GET', 'POST'])
@login_required
def new_sale():
    """Record a new sale transaction"""
    if request.method == 'POST':
        try:
            item_id = int(request.form['item_id'])
            quantity = int(request.form['quantity'])

            item = Inventory.query.get_or_404(item_id)

            # Check if sufficient stock available
            if item.quantity < quantity:
                flash(f'Insufficient stock! Only {item.quantity} units available', 'error')
                return redirect(url_for('sales.new_sale'))

            # Create new sale record
            sale = Sale(
                item_id=item_id,
                quantity_sold=quantity,
                unit_price=item.selling_price,
                total_price=item.selling_price * quantity
            )

            # Decrement inventory
            item.quantity -= quantity

            # Save to database
            db.session.add(sale)
            db.session.commit()

            flash('Sale recorded successfully', 'success')
            return redirect(url_for('sales.sales_by_category'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error recording sale: {str(e)}', 'error')

    # Get available items for dropdown
    items = Inventory.query.filter(Inventory.quantity > 0).order_by(Inventory.name).all()
    return render_template('sales/new.html', items=items)

@bp.route('/by-category')
@login_required
def sales_by_category():
    """Display sales organized by category - main sales view"""
    # Get all categories
    categories = Category.query.all()

    category_sales_data = []

    for category in categories:
        # Get sales for this category
        category_sales = Sale.query.join(Inventory).filter(
            Inventory.category == category.name
        ).all()

        # Calculate totals
        total_revenue = sum(sale.total_price for sale in category_sales)
        total_sales_count = len(category_sales)

        # Get items in this category
        items_in_category = Inventory.query.filter_by(category=category.name).all()
        items_count = len(items_in_category)

        # Get top selling items in this category (for preview)
        top_items = []
        for item in items_in_category[:3]:
            item_sales = Sale.query.filter_by(item_id=item.id).count()
            if item_sales > 0:
                top_items.append(item.name)

        category_sales_data.append({
            'category': category,
            'total_revenue': total_revenue,
            'total_sales': total_sales_count,
            'items_count': items_count,
            'top_items': top_items[:2]  # Show only 2 items in preview
        })

    return render_template('sales/categories.html', categories=category_sales_data)

@bp.route('/api/sales')
@login_required
def api_list_sales():
    """API endpoint - get all sales as JSON"""
    sales = Sale.query.order_by(Sale.sale_date.desc()).all()
    return jsonify([sale.to_dict() for sale in sales])