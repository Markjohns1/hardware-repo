from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required
from app.models.category import Category
from app.models.inventory import Inventory
from app import db

bp = Blueprint('category', __name__, url_prefix='/categories')

@bp.route('/')
@login_required
def list_categories():
    categories = Category.query.order_by(Category.name).all()
    category_counts = {}
    for cat in categories:
        count = Inventory.query.filter_by(category=cat.name).count()
        category_counts[cat.id] = count
    return render_template('categories/list.html', categories=categories, category_counts=category_counts)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_category():
    if request.method == 'POST':
        try:
            category = Category(
                name=request.form['name'].strip(),
                description=request.form.get('description', '').strip()
            )
            db.session.add(category)
            db.session.commit()
            flash('Category added successfully', 'success')
            return redirect(url_for('category.list_categories'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding category: {str(e)}', 'error')
    
    return render_template('categories/add.html')

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_category(id):
    category = Category.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            old_name = category.name
            new_name = request.form['name'].strip()
            
            category.name = new_name
            category.description = request.form.get('description', '').strip()
            
            if old_name != new_name:
                Inventory.query.filter_by(category=old_name).update({'category': new_name})
            
            db.session.commit()
            flash('Category updated successfully', 'success')
            return redirect(url_for('category.list_categories'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating category: {str(e)}', 'error')
    
    return render_template('categories/edit.html', category=category)

@bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_category(id):
    try:
        category = Category.query.get_or_404(id)
        
        item_count = Inventory.query.filter_by(category=category.name).count()
        if item_count > 0:
            flash(f'Cannot delete category "{category.name}" - it has {item_count} items. Please reassign or delete items first.', 'error')
            return redirect(url_for('category.list_categories'))
        
        db.session.delete(category)
        db.session.commit()
        flash('Category deleted successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting category: {str(e)}', 'error')
    
    return redirect(url_for('category.list_categories'))

@bp.route('/api/list')
@login_required
def api_list_categories():
    categories = Category.query.order_by(Category.name).all()
    return jsonify([cat.to_dict() for cat in categories])
