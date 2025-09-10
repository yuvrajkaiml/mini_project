from models import Product, StockMovement
from database.db_config import db
from datetime import datetime

class InventoryService:
    def add_stock(self, product_id, quantity, notes=''):
        """Add stock to a product"""
        product = Product.query.get_or_404(product_id)
        
        stock_before = product.current_stock
        product.current_stock += quantity
        stock_after = product.current_stock
        
        # Record stock movement
        movement = StockMovement(
            product_id=product_id,
            movement_type='in',
            quantity=quantity,
            reason='purchase',
            stock_before=stock_before,
            stock_after=stock_after,
            notes=notes
        )
        
        db.session.add(movement)
        db.session.commit()
        
        return {
            'product': product.to_dict(),
            'movement': movement.to_dict()
        }
    
    def remove_stock(self, product_id, quantity, reason='sale', reference_id=None, notes=''):
        """Remove stock from a product"""
        product = Product.query.get_or_404(product_id)
        
        if product.current_stock < quantity:
            raise ValueError(f'Insufficient stock. Available: {product.current_stock}, Requested: {quantity}')
        
        stock_before = product.current_stock
        product.current_stock -= quantity
        stock_after = product.current_stock
        
        # Record stock movement
        movement = StockMovement(
            product_id=product_id,
            movement_type='out',
            quantity=quantity,
            reason=reason,
            reference_id=reference_id,
            stock_before=stock_before,
            stock_after=stock_after,
            notes=notes
        )
        
        db.session.add(movement)
        db.session.commit()
        
        return {
            'product': product.to_dict(),
            'movement': movement.to_dict()
        }
    
    def get_reorder_suggestions(self):
        """Get products that need reordering"""
        products = Product.query.filter(
            Product.current_stock <= Product.min_stock
        ).all()
        
        suggestions = []
        for product in products:
            # Simple reorder quantity calculation
            reorder_qty = product.max_stock - product.current_stock
            urgency = 'critical' if product.current_stock == 0 else 'high' if product.current_stock <= product.min_stock / 2 else 'medium'
            
            suggestions.append({
                'product': product.to_dict(),
                'suggested_quantity': reorder_qty,
                'urgency': urgency,
                'estimated_cost': reorder_qty * product.cost_price
            })
        
        return sorted(suggestions, key=lambda x: (x['urgency'] == 'critical', x['urgency'] == 'high'), reverse=True)
    
    def adjust_stock(self, product_id, new_quantity, reason='adjustment', notes=''):
        """Adjust stock to a specific quantity"""
        product = Product.query.get_or_404(product_id)
        
        stock_before = product.current_stock
        difference = new_quantity - stock_before
        product.current_stock = new_quantity
        
        # Record stock movement
        movement = StockMovement(
            product_id=product_id,
            movement_type='in' if difference > 0 else 'out',
            quantity=abs(difference),
            reason=reason,
            stock_before=stock_before,
            stock_after=new_quantity,
            notes=notes
        )
        
        db.session.add(movement)
        db.session.commit()
        
        return {
            'product': product.to_dict(),
            'movement': movement.to_dict()
        }
