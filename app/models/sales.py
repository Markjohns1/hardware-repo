from app import db
from datetime import datetime

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('inventory.id'), nullable=False)
    quantity_sold = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    sale_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    item = db.relationship('Inventory', back_populates='sales')
    

    def to_dict(self):
        return {
            'id': self.id,
            'item_id': self.item_id,
            'item_name': self.item.name if self.item else f"Item #{self.item_id}",
            'quantity_sold': self.quantity_sold,
            'unit_price': self.unit_price,
            'total_price': self.total_price,
            'sale_date': self.sale_date.strftime('%Y-%m-%d %H:%M:%S')
        }
