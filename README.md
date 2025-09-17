# Salon Booking System - Full Stack Application

A comprehensive salon booking system built with React.js frontend, Python Flask backend, and PostgreSQL database.

## Features

- **Real-time Booking System**: Book appointments with real-time availability updates
- **Employee Scheduling**: Drag-and-drop shift management with visual calendar
- **Membership Management**: Customer profiles, loyalty points, and stored value
- **Marketing Campaigns**: Tag-based customer segmentation and push notifications
- **Sales Dashboard**: Revenue tracking, charts, and reporting
- **Wallet System**: Stored value and voucher management

## Tech Stack

### Frontend
- React.js 18
- CSS3 with pink theme
- Axios for API calls
- React Router for navigation
- Chart.js for data visualization

### Backend
- Python 3.9+
- Flask
- SQLAlchemy ORM
- PostgreSQL database
- Flask-CORS for cross-origin requests

## Project Structure

```
salon_booking/
├── frontend/                 # React.js frontend
│   ├── public/
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API service functions
│   │   ├── styles/         # CSS files
│   │   └── utils/          # Utility functions
│   ├── package.json
│   └── README.md
├── backend/                 # Python Flask backend
│   ├── app/
│   │   ├── models/         # Database models
│   │   ├── routes/         # API routes
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utility functions
│   ├── tests/              # Unit tests
│   ├── requirements.txt
│   └── README.md
├── database/               # Database scripts
│   ├── init.sql           # Database initialization
│   └── migrations/        # Database migrations
└── docs/                  # Documentation
    ├── testing.md         # Testing guide
    └── api.md            # API documentation
```

## Quick Start

### Prerequisites
- Node.js 16+
- Python 3.9+
- PostgreSQL 12+

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd salon_booking
   ```

2. **Setup Backend (Choose one method)**

   **Method A: Using the setup script (Recommended)**
   ```bash
   cd backend
   python3 setup.py
   ```

   **Method B: Using the shell script**
   ```bash
   cd backend
   chmod +x install_dependencies.sh
   ./install_dependencies.sh
   ```

   **Method C: Manual installation**
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Setup Database**
   ```bash
   # For PostgreSQL (Recommended)
   createdb salon_booking
   psql salon_booking < database/init.sql
   
   # For SQLite (Development only)
   # No setup needed - will create database automatically
   ```

4. **Setup Frontend**
   ```bash
   cd frontend
   npm install
   ```

### Running the Application

1. **Start Backend Server**
   ```bash
   cd backend
   python app.py
   ```
   Backend will run on http://localhost:5000

2. **Start Frontend Development Server**
   ```bash
   cd frontend
   npm start
   ```
   Frontend will run on http://localhost:3000

3. **Access the Application**
   Open your browser and navigate to http://localhost:3000

## Testing

See [docs/testing.md](docs/testing.md) for detailed testing instructions.

## API Documentation

See [docs/api.md](docs/api.md) for complete API documentation.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## Troubleshooting

### Common Issues

#### Backend Issues

**ModuleNotFoundError: No module named 'flask_cors'**
```bash
# Solution: Install dependencies
cd backend
pip install -r requirements.txt

# Or use the setup script
python3 setup.py
```

**Database Connection Error**
```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql

# Create database if it doesn't exist
createdb salon_booking

# Check .env file configuration
cat backend/.env
```

**Port Already in Use**
```bash
# Kill process using port 5000
lsof -ti:5000 | xargs kill -9

# Or use a different port
export FLASK_RUN_PORT=5001
python3 app.py
```

#### Frontend Issues

**Module not found errors**
```bash
# Clear cache and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
```

**Port 3000 already in use**
```bash
# Use a different port
PORT=3001 npm start
```

### Getting Help

1. Check the [Testing Guide](docs/testing.md) for detailed setup instructions
2. Ensure all prerequisites are installed
3. Check that all environment variables are set correctly
4. Verify database connection settings

## License

MIT License
