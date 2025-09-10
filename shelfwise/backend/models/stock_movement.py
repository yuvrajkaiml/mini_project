from datetime import datetime
from database.db_config import db

class StockMovement(db.Model):
    __tablename__ = 'stock_movements'
    
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    movement_type = db.Column(db.String(20), nullable=False)  # 'in' or 'out'
    quantity = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(50))  # 'purchase', 'sale', 'adjustment', 'damage'
    reference_id = db.Column(db.Integer)  # Reference to sale_id if applicable
    stock_before = db.Column(db.Integer)
    stock_after = db.Column(db.Integer)
    movement_date = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.String(255))
    
    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'product_name': self.product.name if self.product else None,
            'movement_type': self.movement_type,
            'quantity': self.quantity,
            'reason': self.reason,
            'stock_before': self.stock_before,
            'stock_after': self.stock_after,
            'movement_date': self.movement_date.isoformat() if self.movement_date else None,
            'notes': self.notes
        }
