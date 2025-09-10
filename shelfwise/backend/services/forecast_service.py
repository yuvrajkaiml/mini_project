import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from models import Sale, Product
from sqlalchemy import func
from database.db_config import db

class ForecastService:
    def __init__(self):
        self.min_data_points = 7  # Minimum days of data needed for forecasting
    
    def get_product_forecast(self, product_id, days_ahead=7):
        """Forecast demand for a specific product"""
        # Get historical sales data
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)  # Use last 30 days
        
        sales = db.session.query(
            func.date(Sale.sale_date).label('date'),
            func.sum(Sale.quantity).label('quantity')
        ).filter(
            Sale.product_id == product_id,
            Sale.sale_date >= start_date
        ).group_by(
            func.date(Sale.sale_date)
        ).all()
        
        if len(sales) < self.min_data_points:
            return self._simple_average_forecast(product_id, days_ahead)
        
        # Convert to pandas DataFrame
        df = pd.DataFrame(sales, columns=['date', 'quantity'])
        df['date'] = pd.to_datetime(df['date'])
        df = df.set_index('date')
        
        # Fill missing dates with 0
        idx = pd.date_range(start_date.date(), end_date.date())
        df = df.reindex(idx, fill_value=0)
        
        # Simple moving average forecast
        forecast = self._moving_average_forecast(df['quantity'].values, days_ahead)
        
        # Calculate confidence intervals
        std_dev = np.std(df['quantity'].values)
        lower_bound = max(0, forecast - std_dev)
        upper_bound = forecast + std_dev
        
        product = Product.query.get(product_id)
        
        return {
            'product_id': product_id,
            'product_name': product.name if product else None,
            'forecast_days': days_ahead,
            'predicted_demand': round(forecast, 2),
            'lower_bound': round(lower_bound, 2),
            'upper_bound': round(upper_bound, 2),
            'confidence': 'high' if len(sales) >= 20 else 'medium' if len(sales) >= 10 else 'low',
            'recommendation': self._get_recommendation(product, forecast)
        }
    
    def _simple_average_forecast(self, product_id, days_ahead):
        """Simple average when not enough data"""
        # Get average daily sales
        sales = Sale.query.filter_by(product_id=product_id).all()
        
        if not sales:
            return {
                'product_id': product_id,
                'forecast_days': days_ahead,
                'predicted_demand': 0,
                'confidence': 'low',
                'message': 'No historical sales data available'
            }
        
        total_quantity = sum(s.quantity for s in sales)
        days_with_sales = len(set(s.sale_date.date() for s in sales))
        avg_daily = total_quantity / days_with_sales if days_with_sales > 0 else 0
        
        product = Product.query.get(product_id)
        
        return {
            'product_id': product_id,
            'product_name': product.name if product else None,
            'forecast_days': days_ahead,
            'predicted_demand': round(avg_daily * days_ahead, 2),
            'confidence': 'low',
            'recommendation': self._get_recommendation(product, avg_daily * days_ahead)
        }
    
    def _moving_average_forecast(self, data, days_ahead, window=7):
        """Simple moving average forecast"""
        if len(data) < window:
            window = len(data)
        
        # Calculate moving average
        recent_avg = np.mean(data[-window:])
        
        # Apply trend adjustment
        if len(data) >= 14:
            week1_avg = np.mean(data[-14:-7])
            week2_avg = np.mean(data[-7:])
            trend = week2_avg - week1_avg
            forecast = recent_avg + (trend * 0.3)  # Apply 30% of trend
        else:
            forecast = recent_avg
        
        return max(0, forecast * days_ahead)
    
    def _get_recommendation(self, product, predicted_demand):
        """Get stocking recommendation based on forecast"""
        if not product:
            return "Product not found"
        
        days_of_stock = product.current_stock / (predicted_demand / 7) if predicted_demand > 0 else float('inf')
        
        if days_of_stock < 3:
            return f"URGENT: Restock immediately. Only {days_of_stock:.1f} days of stock remaining."
        elif days_of_stock < 7:
            return f"Plan to restock soon. {days_of_stock:.1f} days of stock remaining."
        elif days_of_stock > 30:
            return f"Well stocked. Consider reducing order quantities."
        else:
            return f"Stock levels adequate for {days_of_stock:.1f} days."
    
    def get_all_forecasts(self, days_ahead=7):
        """Get forecasts for all products"""
        products = Product.query.all()
        forecasts = []
        
        for product in products:
            forecast = self.get_product_forecast(product.id, days_ahead)
            forecasts.append(forecast)
        
        # Sort by urgency (lowest days of stock first)
        forecasts.sort(key=lambda x: x.get('predicted_demand', 0), reverse=True)
        
        return forecasts
    
    def get_seasonal_patterns(self, product_id):
        """Detect weekly patterns in sales"""
        # Get last 4 weeks of data
        end_date = datetime.now()
        start_date = end_date - timedelta(days=28)
        
        sales = db.session.query(
            func.strftime('%w', Sale.sale_date).label('day_of_week'),
            func.avg(Sale.quantity).label('avg_quantity')
        ).filter(
            Sale.product_id == product_id,
            Sale.sale_date >= start_date
        ).group_by(
            func.strftime('%w', Sale.sale_date)
        ).all()
        
        if not sales:
            return None
        
        # Map day numbers to names
        day_names = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
        patterns = {}
        
        for day_num, avg_qty in sales:
            day_name = day_names[int(day_num)]
            patterns[day_name] = round(avg_qty, 2)
        
        return patterns
