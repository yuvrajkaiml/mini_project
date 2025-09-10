# ShelfWise - Intelligent Retail Assistant for Small Merchants

## 🏪 Overview

ShelfWise is a lightweight, intelligent retail management system designed to empower small shop owners by automating inventory control, sales analysis, and product demand forecasting. It helps merchants track stock levels, manage sales, and make data-driven decisions to improve operational efficiency and profitability.

## ✨ Key Features

- **📦 Inventory Management**: Track product stock levels, costs, and selling prices
- **💰 Sales Tracking**: Record sales transactions and track daily revenue/profit
- **📊 Real-time Analytics**: View sales trends, top products, and business metrics
- **🔮 Demand Forecasting**: ML-powered predictions for product demand
- **🚨 Smart Alerts**: Low stock warnings and reorder suggestions
- **📱 Offline Support**: Works without internet, syncs when connection is restored
- **📈 Dashboard**: Comprehensive overview of business health

## 🛠️ Technology Stack

### Backend
- **Flask**: Python web framework
- **SQLAlchemy**: Database ORM
- **SQLite**: Lightweight database
- **Pandas & NumPy**: Data analysis
- **Scikit-learn**: Machine learning for demand forecasting

### Frontend
- **HTML5/CSS3/JavaScript**: Pure web technologies (no build tools required)
- **LocalStorage**: Offline data persistence
- **Responsive Design**: Works on desktop and mobile

## 📋 Prerequisites

- Python 3.7 or higher
- Web browser (Chrome, Firefox, Safari, or Edge)

## 🚀 Quick Start

### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Run the Flask application
python app.py
```

The backend server will start at `http://localhost:5000`

### 2. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Open index.html in your browser
# Or use a simple HTTP server:
python -m http.server 8080
```

Then open `http://localhost:8080` in your browser

## 📱 Usage Guide

### Dashboard
- View key metrics: total products, low stock items, today's revenue/profit
- Check alerts for stock issues
- Get a quick overview of business health

### Inventory Management
- Add new products with pricing and stock levels
- Update stock quantities
- Search and filter products
- View stock status (normal, low, out of stock)

### Sales Recording
- Record sales transactions
- Select products and quantities
- Track customer information
- Multiple payment methods (cash, card, UPI)

### Demand Forecasting
- View predicted demand for next 7/14/30 days
- Get confidence levels for predictions
- Receive stocking recommendations
- See reorder suggestions with urgency levels

## 🔌 API Endpoints

### Products
- `GET /api/products/` - List all products
- `POST /api/products/` - Add new product
- `PUT /api/products/{id}` - Update product
- `DELETE /api/products/{id}` - Delete product
- `GET /api/products/low-stock` - Get low stock products
- `POST /api/products/{id}/add-stock` - Add stock to product

### Sales
- `GET /api/sales/` - List sales
- `POST /api/sales/` - Record new sale
- `GET /api/sales/today` - Today's sales summary
- `GET /api/sales/analytics` - Sales analytics
- `GET /api/sales/top-products` - Top selling products

### Forecasting
- `GET /api/forecast/product/{id}` - Product demand forecast
- `GET /api/forecast/all` - All products forecast
- `GET /api/forecast/reorder-suggestions` - Reorder recommendations

## 💾 Data Storage

- **Database**: SQLite database stored as `shelfwise.db` in the backend directory
- **Offline Storage**: Browser LocalStorage for offline functionality
- **Auto-sync**: Automatic synchronization when connection is restored

## 🎯 Sample Data

The application comes with 10 pre-loaded sample products including:
- Rice, Sugar, Cooking Oil (Groceries)
- Wheat Flour (Grains)
- Tea Leaves (Beverages)
- Milk, Eggs (Dairy)
- Bread (Bakery)
- Tomatoes (Vegetables)

## 🔐 Security Notes

This is an MVP version. For production use, consider:
- Adding user authentication
- Implementing HTTPS
- Securing API endpoints
- Adding data validation
- Implementing backup mechanisms

## 📊 Business Benefits

1. **Reduce Stockouts**: ML predictions help maintain optimal stock levels
2. **Increase Profitability**: Track margins and identify best-selling products
3. **Save Time**: Automated tracking replaces manual bookkeeping
4. **Make Better Decisions**: Data-driven insights for purchasing and pricing
5. **Work Offline**: No dependency on constant internet connection

## 🤝 Contributing

This is an MVP implementation. Enhancements welcome:
- User authentication system
- Multi-store support
- Advanced analytics
- Mobile app development
- Cloud deployment
- Export reports (PDF/Excel)

## 📝 License

This project is open-source and available for educational and commercial use.

## 🆘 Support

For issues or questions:
1. Check the console for error messages
2. Ensure Python and dependencies are installed correctly
3. Verify the backend server is running on port 5000
4. Check browser compatibility (modern browsers required)

## 🎉 Getting Started

1. Start the backend server
2. Open the frontend in your browser
3. Add your products to inventory
4. Start recording sales
5. View insights and forecasts
6. Make data-driven decisions!

---

**ShelfWise** - Empowering small retailers with intelligent technology 🚀
