from models import Sale, Product
from database.db_config import db
from services.inventory_service import InventoryService
from datetime import datetime, timedelta
from sqlalchemy import func

class SalesService:
    def __init__(self):
        self.inventory_service = InventoryService()
    
    def process_sale(self, product_id, quantity, customer_name=None, payment_method='cash', notes=''):
        """Process a sale transaction"""
        product = Product.query.get_or_404(product_id)
        
        # Check stock availability
        if product.current_stock < quantity:
            raise ValueError(f'Insufficient stock. Available: {product.current_stock}, Requested: {quantity}')
        
        # Calculate prices
        unit_price = product.selling_price
        total_price = unit_price * quantity
        cost_price = product.cost_price * quantity
        profit = total_price - cost_price
        
        # Create sale record
        sale = Sale(
            product_id=product_id,
            quantity=quantity,
            unit_price=unit_price,
            total_price=total_price,
            cost_price=cost_price,
            profit=profit,
            customer_name=customer_name,
            payment_method=payment_method,
            notes=notes
        )
        
        db.session.add(sale)
        db.session.flush()  # Get sale ID before committing
        
        # Update inventory
        self.inventory_service.remove_stock(
            product_id=product_id,
            quantity=quantity,
            reason='sale',
            reference_id=sale.id
        )
        
        db.session.commit()
        
        return sale.to_dict()
    
    def get_sales_analytics(self, days=7):
        """Get sales analytics for specified number of days"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Get sales in date range
        sales = Sale.query.filter(
            Sale.sale_date >= start_date,
            Sale.sale_date <= end_date
        ).all()
        
        # Calculate daily sales
        daily_sales = {}
        for sale in sales:
            date_key = sale.sale_date.date().isoformat()
            if date_key not in daily_sales:
                daily_sales[date_key] = {
                    'revenue': 0,
                    'profit': 0,
                    'transactions': 0,
                    'units_sold': 0
                }
            daily_sales[date_key]['revenue'] += sale.total_price
            daily_sales[date_key]['profit'] += sale.profit or 0
            daily_sales[date_key]['transactions'] += 1
            daily_sales[date_key]['units_sold'] += sale.quantity
        
        # Calculate totals
        total_revenue = sum(s.total_price for s in sales)
        total_profit = sum(s.profit or 0 for s in sales)
        total_transactions = len(sales)
        total_units = sum(s.quantity for s in sales)
        
        # Calculate averages
        avg_transaction = total_revenue / total_transactions if total_transactions > 0 else 0
        avg_daily_revenue = total_revenue / days if days > 0 else 0
        
        return {
            'period': f'{days} days',
            'start_date': start_date.date().isoformat(),
            'end_date': end_date.date().isoformat(),
            'total_revenue': total_revenue,
            'total_profit': total_profit,
            'total_transactions': total_transactions,
            'total_units_sold': total_units,
            'avg_transaction_value': avg_transaction,
            'avg_daily_revenue': avg_daily_revenue,
            'profit_margin': (total_profit / total_revenue * 100) if total_revenue > 0 else 0,
            'daily_breakdown': daily_sales
        }
    
    def get_top_products(self, days=30, limit=10):
        """Get top selling products by revenue"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Query top products
        results = db.session.query(
            Product,
            func.sum(Sale.quantity).label('total_quantity'),
            func.sum(Sale.total_price).label('total_revenue'),
            func.sum(Sale.profit).label('total_profit'),
            func.count(Sale.id).label('transaction_count')
        ).join(
            Sale, Product.id == Sale.product_id
        ).filter(
            Sale.sale_date >= start_date,
            Sale.sale_date <= end_date
        ).group_by(
            Product.id
        ).order_by(
            func.sum(Sale.total_price).desc()
        ).limit(limit).all()
        
        top_products = []
        for product, qty, revenue, profit, transactions in results:
            top_products.append({
                'product': product.to_dict(),
                'total_quantity_sold': qty,
                'total_revenue': revenue,
                'total_profit': profit,
                'transaction_count': transactions,
                'avg_transaction_value': revenue / transactions if transactions > 0 else 0
            })
        
        return top_products
