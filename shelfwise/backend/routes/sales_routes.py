from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from models import Sale, Product
from database.db_config import db
from services.sales_service import SalesService

sales_bp = Blueprint('sales', __name__, url_prefix='/api/sales')

@sales_bp.route('/', methods=['GET'])
def get_sales():
    """Get sales with optional date filters"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        product_id = request.args.get('product_id')
        
        query = Sale.query
        
        if start_date:
            start = datetime.fromisoformat(start_date)
            query = query.filter(Sale.sale_date >= start)
        
        if end_date:
            end = datetime.fromisoformat(end_date)
            query = query.filter(Sale.sale_date <= end)
        
        if product_id:
            query = query.filter_by(product_id=product_id)
        
        sales = query.order_by(Sale.sale_date.desc()).all()
        return jsonify([s.to_dict() for s in sales]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@sales_bp.route('/', methods=['POST'])
def create_sale():
    """Record a new sale"""
    try:
        data = request.json
        service = SalesService()
        
        sale = service.process_sale(
            product_id=data['product_id'],
            quantity=data['quantity'],
            customer_name=data.get('customer_name'),
            payment_method=data.get('payment_method', 'cash'),
            notes=data.get('notes')
        )
        
        return jsonify(sale), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@sales_bp.route('/today', methods=['GET'])
def get_today_sales():
    """Get today's sales summary"""
    try:
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        tomorrow = today + timedelta(days=1)
        
        sales = Sale.query.filter(
            Sale.sale_date >= today,
            Sale.sale_date < tomorrow
        ).all()
        
        total_revenue = sum(s.total_price for s in sales)
        total_profit = sum(s.profit or 0 for s in sales)
        transaction_count = len(sales)
        
        return jsonify({
            'date': today.date().isoformat(),
            'total_revenue': total_revenue,
            'total_profit': total_profit,
            'transaction_count': transaction_count,
            'sales': [s.to_dict() for s in sales]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@sales_bp.route('/analytics', methods=['GET'])
def get_sales_analytics():
    """Get sales analytics for a period"""
    try:
        days = int(request.args.get('days', 7))
        service = SalesService()
        analytics = service.get_sales_analytics(days)
        return jsonify(analytics), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@sales_bp.route('/top-products', methods=['GET'])
def get_top_products():
    """Get top selling products"""
    try:
        days = int(request.args.get('days', 30))
        limit = int(request.args.get('limit', 10))
        
        service = SalesService()
        top_products = service.get_top_products(days, limit)
        
        return jsonify(top_products), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
