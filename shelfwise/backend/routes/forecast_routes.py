from flask import Blueprint, request, jsonify
from services.forecast_service import ForecastService
from services.inventory_service import InventoryService

forecast_bp = Blueprint('forecast', __name__, url_prefix='/api/forecast')

@forecast_bp.route('/product/<int:product_id>', methods=['GET'])
def get_product_forecast(product_id):
    """Get demand forecast for a specific product"""
    try:
        days = int(request.args.get('days', 7))
        service = ForecastService()
        forecast = service.get_product_forecast(product_id, days)
        return jsonify(forecast), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@forecast_bp.route('/all', methods=['GET'])
def get_all_forecasts():
    """Get forecasts for all products"""
    try:
        days = int(request.args.get('days', 7))
        service = ForecastService()
        forecasts = service.get_all_forecasts(days)
        return jsonify(forecasts), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@forecast_bp.route('/reorder-suggestions', methods=['GET'])
def get_reorder_suggestions():
    """Get intelligent reorder suggestions"""
    try:
        inventory_service = InventoryService()
        suggestions = inventory_service.get_reorder_suggestions()
        return jsonify(suggestions), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@forecast_bp.route('/patterns/<int:product_id>', methods=['GET'])
def get_seasonal_patterns(product_id):
    """Get weekly sales patterns for a product"""
    try:
        service = ForecastService()
        patterns = service.get_seasonal_patterns(product_id)
        
        if patterns:
            return jsonify({
                'product_id': product_id,
                'weekly_patterns': patterns,
                'peak_days': sorted(patterns.items(), key=lambda x: x[1], reverse=True)[:2]
            }), 200
        else:
            return jsonify({
                'product_id': product_id,
                'message': 'Not enough data to detect patterns'
            }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
