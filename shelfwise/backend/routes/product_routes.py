from flask import Blueprint, request, jsonify
from models import Product
from database.db_config import db
from services.inventory_service import InventoryService

product_bp = Blueprint('products', __name__, url_prefix='/api/products')

@product_bp.route('/', methods=['GET'])
def get_products():
    """Get all products with optional filters"""
    try:
        category = request.args.get('category')
        status = request.args.get('status')
        
        query = Product.query
        
        if category:
            query = query.filter_by(category=category)
        
        products = query.all()
        
        if status:
            products = [p for p in products if p.get_stock_status() == status]
        
        return jsonify([p.to_dict() for p in products]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@product_bp.route('/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get a single product by ID"""
    try:
        product = Product.query.get_or_404(product_id)
        return jsonify(product.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@product_bp.route('/', methods=['POST'])
def create_product():
    """Create a new product"""
    try:
        data = request.json
        
        product = Product(
            name=data['name'],
            category=data.get('category'),
            unit=data.get('unit', 'piece'),
            cost_price=data['cost_price'],
            selling_price=data['selling_price'],
            current_stock=data.get('current_stock', 0),
            min_stock=data.get('min_stock', 5),
            max_stock=data.get('max_stock', 100)
        )
        
        db.session.add(product)
        db.session.commit()
        
        return jsonify(product.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@product_bp.route('/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    """Update a product"""
    try:
        product = Product.query.get_or_404(product_id)
        data = request.json
        
        for key, value in data.items():
            if hasattr(product, key):
                setattr(product, key, value)
        
        db.session.commit()
        return jsonify(product.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@product_bp.route('/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """Delete a product"""
    try:
        product = Product.query.get_or_404(product_id)
        db.session.delete(product)
        db.session.commit()
        return jsonify({'message': 'Product deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@product_bp.route('/low-stock', methods=['GET'])
def get_low_stock_products():
    """Get products with low stock"""
    try:
        products = Product.query.filter(Product.current_stock <= Product.min_stock).all()
        return jsonify([p.to_dict() for p in products]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@product_bp.route('/<int:product_id>/add-stock', methods=['POST'])
def add_stock(product_id):
    """Add stock to a product"""
    try:
        data = request.json
        quantity = data.get('quantity', 0)
        notes = data.get('notes', '')
        
        service = InventoryService()
        result = service.add_stock(product_id, quantity, notes)
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400
