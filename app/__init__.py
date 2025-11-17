from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    app.config.from_object(Config)
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    
    from app.models.user import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    with app.app_context():
        from app.routes import auth, inventory_routes, sales_routes, dashboard, category_routes
        
        app.register_blueprint(auth.bp)
        app.register_blueprint(inventory_routes.bp)
        app.register_blueprint(sales_routes.bp)
        app.register_blueprint(dashboard.bp)
        app.register_blueprint(category_routes.bp)
        
        db.create_all()
        seed_data()
    
    return app

def seed_data():
    from app.models.user import User
    from app.models.inventory import Inventory
    from app.models.category import Category
    from werkzeug.security import generate_password_hash
    
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@hardwareshop.com',
            password_hash=generate_password_hash('admin123')
        )
        db.session.add(admin)
        db.session.commit()
        print("✓ Admin user created: username='admin', password='admin123'")
    
    if Category.query.count() == 0:
        default_categories = [
            Category(name='Tools', description='Hand tools and equipment'),
            Category(name='Power Tools', description='Electric and battery-powered tools'),
            Category(name='Painting', description='Paint supplies and accessories'),
            Category(name='Fasteners', description='Nails, screws, bolts, and anchors'),
            Category(name='Measuring', description='Measuring and leveling tools'),
            Category(name='Safety', description='Safety equipment and protective gear'),
            Category(name='Plumbing', description='Plumbing supplies and fixtures'),
            Category(name='Electrical', description='Electrical supplies and components'),
        ]
        db.session.bulk_save_objects(default_categories)
        db.session.commit()
        print("✓ Default categories created")
    
    if Inventory.query.count() == 0:
        demo_items = [
            Inventory(name='Hammer', category='Tools', buying_price=15.00, selling_price=25.00, quantity=20),
            Inventory(name='Screwdriver Set', category='Tools', buying_price=10.00, selling_price=18.00, quantity=15),
            Inventory(name='Drill Machine', category='Power Tools', buying_price=80.00, selling_price=120.00, quantity=8),
            Inventory(name='Paint Brush', category='Painting', buying_price=3.00, selling_price=6.00, quantity=50),
            Inventory(name='Wood Nails (Box)', category='Fasteners', buying_price=5.00, selling_price=9.00, quantity=3),
            Inventory(name='Measuring Tape', category='Measuring', buying_price=7.00, selling_price=12.00, quantity=25),
            Inventory(name='Safety Gloves', category='Safety', buying_price=4.00, selling_price=8.00, quantity=4),
            Inventory(name='Pliers', category='Tools', buying_price=8.00, selling_price=14.00, quantity=18),
        ]
        db.session.bulk_save_objects(demo_items)
        db.session.commit()
        print("✓ Demo inventory items added")
