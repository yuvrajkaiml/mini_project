from flask import Flask, jsonify
from flask_cors import CORS
from database.db_config import db, init_db
import os

# Import routes
from routes.product_routes import product_bp
from routes.sales_routes import sales_bp
from routes.forecast_routes import forecast_bp

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shelfwise.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Initialize database
    init_db(app)
    
    # Register blueprints
    app.register_blueprint(product_bp)
    app.register_blueprint(sales_bp)
    app.register_blueprint(forecast_bp)
    
    # Health check route
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({'status': 'healthy', 'service': 'ShelfWise API'}), 200
    
    # Dashboard summary route
    @app.route('/api/dashboard', methods=['GET'])
    def get_dashboard_summary():
        try:
            from models import Product, Sale
            from datetime import datetime, timedelta
            from services.inventory_service import InventoryService
            
            # Get counts
            total_products = Product.query.count()
            low_stock_count = Product.query.filter(Product.current_stock <= Product.min_stock).count()
            out_of_stock_count = Product.query.filter(Product.current_stock == 0).count()
            
            # Get today's sales
            today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            today_sales = Sale.query.filter(Sale.sale_date >= today).all()
            today_revenue = sum(s.total_price for s in today_sales)
            today_profit = sum(s.profit or 0 for s in today_sales)
            
            # Get inventory value
            products = Product.query.all()
            inventory_value = sum(p.current_stock * p.cost_price for p in products)
            potential_revenue = sum(p.current_stock * p.selling_price for p in products)
            
            # Get reorder suggestions count
            inv_service = InventoryService()
            reorder_suggestions = inv_service.get_reorder_suggestions()
            
            return jsonify({
                'products': {
                    'total': total_products,
                    'low_stock': low_stock_count,
                    'out_of_stock': out_of_stock_count
                },
                'today': {
                    'revenue': today_revenue,
                    'profit': today_profit,
                    'transactions': len(today_sales)
                },
                'inventory': {
                    'total_value': inventory_value,
                    'potential_revenue': potential_revenue,
                    'reorder_needed': len(reorder_suggestions)
                }
            }), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    
    # Create sample data for testing
    with app.app_context():
        from models import Product
        
        # Check if database is empty
        if Product.query.count() == 0:
            # Add sample products
            sample_products = [
                Product(name='Rice (5kg)', category='Grains', unit='bag', cost_price=800, selling_price=1000, current_stock=25, min_stock=10),
                Product(name='Sugar (1kg)', category='Groceries', unit='packet', cost_price=120, selling_price=150, current_stock=40, min_stock=15),
                Product(name='Cooking Oil (1L)', category='Groceries', unit='bottle', cost_price=180, selling_price=220, current_stock=5, min_stock=10),
                Product(name='Wheat Flour (10kg)', category='Grains', unit='bag', cost_price=450, selling_price=550, current_stock=20, min_stock=8),
                Product(name='Salt (1kg)', category='Groceries', unit='packet', cost_price=20, selling_price=30, current_stock=50, min_stock=20),
                Product(name='Tea Leaves (250g)', category='Beverages', unit='packet', cost_price=80, selling_price=100, current_stock=3, min_stock=10),
                Product(name='Milk (500ml)', category='Dairy', unit='packet', cost_price=25, selling_price=35, current_stock=30, min_stock=15),
                Product(name='Bread', category='Bakery', unit='loaf', cost_price=35, selling_price=45, current_stock=15, min_stock=10),
                Product(name='Eggs (dozen)', category='Dairy', unit='tray', cost_price=140, selling_price=180, current_stock=8, min_stock=5),
                Product(name='Tomatoes (1kg)', category='Vegetables', unit='kg', cost_price=40, selling_price=60, current_stock=12, min_stock=5),
            ]
            
            for product in sample_products:
                db.session.add(product)
            
            db.session.commit()
            print("Sample data created successfully!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
