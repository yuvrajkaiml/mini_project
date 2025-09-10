# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

ShelfWise is a lightweight retail management system for small shop owners with Flask backend and vanilla JavaScript frontend, featuring inventory management, sales tracking, demand forecasting, and offline support.

## Development Commands

### Backend Setup and Running
```powershell
# Navigate to backend directory
cd C:\Projects\shelfwise\backend

# Install dependencies
pip install -r requirements.txt

# Run Flask application (starts on port 5000)
python app.py

# The backend will auto-create sample products on first run
```

### Frontend Setup and Running
```powershell
# Navigate to frontend directory  
cd C:\Projects\shelfwise\frontend

# Option 1: Open directly in browser
start index.html

# Option 2: Serve with Python HTTP server
python -m http.server 8080
# Then open http://localhost:8080
```

### Database Operations
```powershell
# Database is SQLite, located at backend/shelfwise.db
# To reset database, delete the file and restart Flask app
del C:\Projects\shelfwise\backend\shelfwise.db
```

## Architecture Overview

### Backend Structure (Flask + SQLAlchemy)

The backend follows a layered architecture pattern:

1. **API Layer** (`app.py` + `routes/`): Flask blueprints handle HTTP requests
   - `product_routes.py`: Product CRUD operations and stock management
   - `sales_routes.py`: Sales recording and analytics
   - `forecast_routes.py`: ML-powered demand forecasting

2. **Service Layer** (`services/`): Business logic and ML algorithms
   - `inventory_service.py`: Stock calculations and reorder suggestions
   - `sales_service.py`: Sales analytics and revenue calculations
   - `forecast_service.py`: Scikit-learn based demand prediction using historical sales data

3. **Data Layer** (`models/` + `database/`): SQLAlchemy ORM models
   - `Product`: Inventory items with stock tracking
   - `Sale`: Transaction records with profit calculation
   - `StockMovement`: Audit trail for inventory changes

### Frontend Architecture (Vanilla JavaScript SPA)

Single-page application with tab-based navigation:

1. **app.js**: Main application logic
   - State management for products and sales
   - API communication with error handling
   - Offline support using LocalStorage
   - Tab navigation and dynamic content loading

2. **index.html**: Single HTML file with:
   - Dashboard view with real-time metrics
   - Inventory management interface
   - Sales recording form
   - Demand forecasting dashboard

3. **styles.css**: Responsive design with:
   - Mobile-first approach
   - Status indicators (color-coded stock levels)
   - Clean material-inspired UI

### Key Architectural Decisions

1. **No Build Tools**: Frontend uses vanilla JavaScript for simplicity - suitable for small merchants without technical expertise

2. **Offline-First Design**: LocalStorage caching enables operations without internet, syncing when connection restored

3. **ML Integration**: Scikit-learn provides lightweight demand forecasting without external dependencies

4. **SQLite Database**: Zero-configuration database perfect for single-store deployment

5. **CORS-Enabled API**: Frontend and backend can run on different ports/domains

## API Endpoints Reference

### Products
- `GET /api/products/` - List all products with stock status
- `POST /api/products/` - Add new product
- `PUT /api/products/{id}` - Update product details
- `DELETE /api/products/{id}` - Delete product
- `GET /api/products/low-stock` - Products below minimum stock
- `POST /api/products/{id}/add-stock` - Increase stock quantity

### Sales
- `GET /api/sales/` - List all sales transactions
- `POST /api/sales/` - Record new sale (auto-updates stock)
- `GET /api/sales/today` - Today's summary (revenue, profit, count)
- `GET /api/sales/analytics` - Historical sales analytics
- `GET /api/sales/top-products` - Best-selling products

### Forecasting
- `GET /api/forecast/product/{id}` - Individual product demand forecast
- `GET /api/forecast/all` - All products forecast summary
- `GET /api/forecast/reorder-suggestions` - ML-based reorder recommendations

### Dashboard
- `GET /api/dashboard` - Aggregated metrics for dashboard view
- `GET /health` - Health check endpoint

## Data Flow

1. **Sales Recording Flow**:
   - User submits sale form → POST to `/api/sales/`
   - Backend creates Sale record → Updates Product stock
   - Returns updated stock levels → Frontend updates UI
   - Data saved to LocalStorage for offline access

2. **Demand Forecasting Flow**:
   - Background service analyzes historical sales patterns
   - Scikit-learn model predicts next 7/14/30 day demand
   - Compares with current stock to generate reorder suggestions
   - Urgency levels based on stock runway calculations

3. **Offline Sync Flow**:
   - All API responses cached in LocalStorage
   - Offline operations queued in browser
   - On reconnection, queued operations sync to backend
   - Conflict resolution favors latest timestamp

## Important Implementation Details

- **Stock Status Logic**: Products marked as 'low_stock' when current_stock <= min_stock, 'out_of_stock' when current_stock == 0
- **Profit Calculation**: Automatically calculated as (selling_price - cost_price) * quantity for each sale
- **Sample Data**: 10 pre-configured products loaded on first run for testing
- **CORS Configuration**: All origins allowed for `/api/*` routes (change in production)
- **Error Handling**: Frontend falls back to cached data when API unavailable
- **Payment Methods**: Supports cash, card, and UPI payment types

## Development Tips

- Frontend automatically tries to reconnect to backend every 30 seconds when offline
- Dashboard refreshes every 60 seconds when active
- Stock levels update in real-time after each sale
- Forecast accuracy improves with more sales data (minimum 7 days recommended)
