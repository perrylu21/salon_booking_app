# Salon Booking System - Testing Guide

This document provides comprehensive instructions for testing the Salon Booking System, including unit tests, integration tests, and manual testing procedures.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Backend Testing](#backend-testing)
3. [Frontend Testing](#frontend-testing)
4. [Integration Testing](#integration-testing)
5. [Manual Testing](#manual-testing)
6. [Performance Testing](#performance-testing)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

Before running tests, ensure you have the following installed:

- Python 3.9+
- Node.js 16+
- PostgreSQL 12+
- Git

## Backend Testing

### Setup Test Environment

1. **Install Dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Set Environment Variables**
   ```bash
   export FLASK_ENV=testing
   export DATABASE_URL=sqlite:///:memory:  # For unit tests
   # OR
   export DATABASE_URL=postgresql://username:password@localhost/salon_booking_test  # For integration tests
   ```

3. **Create Test Database** (for integration tests)
   ```bash
   createdb salon_booking_test
   ```

### Running Unit Tests

1. **Run All Tests**
   ```bash
   cd backend
   pytest
   ```

2. **Run Specific Test Files**
   ```bash
   # Test models only
   pytest tests/test_models.py
   
   # Test routes only
   pytest tests/test_routes.py
   ```

3. **Run with Coverage Report**
   ```bash
   pytest --cov=app --cov-report=html --cov-report=term
   ```

4. **Run with Verbose Output**
   ```bash
   pytest -v
   ```

5. **Run Specific Test Functions**
   ```bash
   pytest tests/test_models.py::TestMemberModel::test_create_member
   ```

### Test Categories

#### Model Tests (`test_models.py`)

Tests for database models and their methods:

- **Member Model Tests**
  - Creating members
  - Adding/deducting stored value
  - Adding loyalty points
  - Validation rules

- **Employee Model Tests**
  - Creating employees
  - Skills and days off management
  - Availability checking

- **Service Model Tests**
  - Creating services
  - Duration calculations
  - Employee compatibility

- **Booking Model Tests**
  - Creating bookings
  - Status transitions (scheduled → confirmed → completed)
  - Cancellation logic
  - Discount calculations

- **Schedule Model Tests**
  - Creating schedules
  - Time calculations
  - Availability checking

- **Voucher Model Tests**
  - Creating vouchers
  - Validation logic
  - Usage tracking

#### Route Tests (`test_routes.py`)

Tests for API endpoints:

- **Health Check Tests**
  - Basic health endpoint

- **Booking Route Tests**
  - CRUD operations
  - Status updates
  - Availability checking

- **Member Route Tests**
  - CRUD operations
  - Wallet operations
  - Tag management

- **Employee Route Tests**
  - CRUD operations
  - Role and department management

- **Schedule Route Tests**
  - CRUD operations
  - Week view functionality

- **Report Route Tests**
  - Dashboard data
  - Various reports
  - CSV export

### Writing New Tests

1. **Model Test Example**
   ```python
   def test_new_feature(self, app, sample_data):
       """Test description."""
       with app.app_context():
           # Arrange
           # Act
           # Assert
   ```

2. **Route Test Example**
   ```python
   def test_new_endpoint(self, client, sample_data):
       """Test description."""
       # Arrange
       data = {'key': 'value'}
       
       # Act
       response = client.post('/api/endpoint', json=data)
       
       # Assert
       assert response.status_code == 200
       data = json.loads(response.data)
       assert data['success'] == True
   ```

## Frontend Testing

### Setup Test Environment

1. **Install Dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Run Tests**
   ```bash
   # Run all tests
   npm test
   
   # Run tests in watch mode
   npm test -- --watch
   
   # Run tests with coverage
   npm test -- --coverage
   ```

### Test Structure

```
frontend/src/
├── __tests__/
│   ├── components/
│   │   ├── Layout.test.js
│   │   ├── BookingForm.test.js
│   │   └── MemberCard.test.js
│   ├── pages/
│   │   ├── Dashboard.test.js
│   │   ├── BookingPage.test.js
│   │   └── MembersPage.test.js
│   ├── services/
│   │   └── api.test.js
│   └── contexts/
│       ├── BookingContext.test.js
│       └── MemberContext.test.js
```

### Writing Frontend Tests

1. **Component Test Example**
   ```javascript
   import { render, screen, fireEvent } from '@testing-library/react';
   import { BookingForm } from '../BookingForm';
   
   describe('BookingForm', () => {
     test('renders form fields', () => {
       render(<BookingForm />);
       
       expect(screen.getByLabelText(/member/i)).toBeInTheDocument();
       expect(screen.getByLabelText(/service/i)).toBeInTheDocument();
       expect(screen.getByLabelText(/date/i)).toBeInTheDocument();
     });
     
     test('submits form with valid data', () => {
       const mockOnSubmit = jest.fn();
       render(<BookingForm onSubmit={mockOnSubmit} />);
       
       // Fill form
       fireEvent.change(screen.getByLabelText(/member/i), {
         target: { value: 'John Doe' }
       });
       
       // Submit form
       fireEvent.click(screen.getByRole('button', { name: /submit/i }));
       
       expect(mockOnSubmit).toHaveBeenCalledWith({
         member: 'John Doe',
         // ... other fields
       });
     });
   });
   ```

2. **Context Test Example**
   ```javascript
   import { renderHook, act } from '@testing-library/react';
   import { BookingProvider, useBooking } from '../BookingContext';
   
   describe('BookingContext', () => {
     test('loads bookings on mount', async () => {
       const wrapper = ({ children }) => (
         <BookingProvider>{children}</BookingProvider>
       );
       
       const { result } = renderHook(() => useBooking(), { wrapper });
       
       await act(async () => {
         await result.current.loadBookings();
       });
       
       expect(result.current.bookings).toHaveLength(0);
       expect(result.current.loading).toBe(false);
     });
   });
   ```

## Integration Testing

### Full Stack Testing

1. **Start Backend Server**
   ```bash
   cd backend
   python app.py
   ```

2. **Start Frontend Server** (in new terminal)
   ```bash
   cd frontend
   npm start
   ```

3. **Run Integration Tests**
   ```bash
   # Backend integration tests
   cd backend
   pytest tests/integration/ -v
   
   # Frontend integration tests
   cd frontend
   npm run test:integration
   ```

### API Testing with Postman/Insomnia

1. **Import API Collection**
   - Import the provided Postman collection
   - Set environment variables for base URL and auth tokens

2. **Test Scenarios**
   - Create member → Create booking → Update booking → Complete booking
   - Create employee → Create schedule → Check availability
   - Generate reports and verify data accuracy

## Manual Testing

### Test Scenarios

#### 1. Member Management
- [ ] Create new member
- [ ] Update member information
- [ ] Add stored value
- [ ] Add loyalty points
- [ ] Add/remove tags
- [ ] Search and filter members

#### 2. Employee Management
- [ ] Create new employee
- [ ] Update employee information
- [ ] Set skills and availability
- [ ] Create work schedule
- [ ] Check availability

#### 3. Booking Management
- [ ] Create new booking
- [ ] Check availability
- [ ] Confirm booking
- [ ] Start service
- [ ] Complete service
- [ ] Cancel booking
- [ ] Mark as no-show

#### 4. Schedule Management
- [ ] Create weekly schedule
- [ ] Drag and drop employee assignments
- [ ] Save schedule
- [ ] Navigate between weeks
- [ ] View schedule conflicts

#### 5. Reports and Analytics
- [ ] View dashboard
- [ ] Generate revenue reports
- [ ] Export data to CSV
- [ ] Filter reports by date range
- [ ] View service performance

#### 6. Marketing Features
- [ ] Create customer tags
- [ ] Segment customers
- [ ] Create marketing campaigns
- [ ] Send notifications

### Browser Testing

Test on multiple browsers:
- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)

### Mobile Testing

Test responsive design:
- [ ] iPhone (Safari)
- [ ] Android (Chrome)
- [ ] Tablet (iPad/Android)

## Performance Testing

### Load Testing

1. **Install Artillery**
   ```bash
   npm install -g artillery
   ```

2. **Create Load Test Script**
   ```yaml
   # load-test.yml
   config:
     target: 'http://localhost:5000'
     phases:
       - duration: 60
         arrivalRate: 10
   scenarios:
     - name: "API Load Test"
       requests:
         - get:
             url: "/api/health"
         - get:
             url: "/api/bookings"
         - get:
             url: "/api/members"
   ```

3. **Run Load Test**
   ```bash
   artillery run load-test.yml
   ```

### Database Performance

1. **Check Query Performance**
   ```sql
   EXPLAIN ANALYZE SELECT * FROM bookings 
   WHERE appointment_date >= '2024-01-01' 
   AND appointment_date <= '2024-01-31';
   ```

2. **Monitor Database Metrics**
   - Connection count
   - Query execution time
   - Index usage

## Troubleshooting

### Common Issues

#### Backend Issues

1. **Database Connection Errors**
   ```bash
   # Check PostgreSQL status
   sudo systemctl status postgresql
   
   # Check database exists
   psql -l | grep salon_booking
   ```

2. **Import Errors**
   ```bash
   # Check Python path
   export PYTHONPATH="${PYTHONPATH}:$(pwd)"
   
   # Install missing dependencies
   pip install -r requirements.txt
   ```

3. **Test Failures**
   ```bash
   # Run with verbose output
   pytest -v -s
   
   # Run specific test
   pytest tests/test_models.py::TestMemberModel::test_create_member -v -s
   ```

#### Frontend Issues

1. **Build Errors**
   ```bash
   # Clear cache and reinstall
   rm -rf node_modules package-lock.json
   npm install
   ```

2. **Test Failures**
   ```bash
   # Run tests with debug output
   npm test -- --verbose
   
   # Update snapshots
   npm test -- --updateSnapshot
   ```

### Debug Mode

1. **Backend Debug**
   ```bash
   export FLASK_DEBUG=1
   python app.py
   ```

2. **Frontend Debug**
   ```bash
   # Add debug logging
   console.log('Debug info:', data);
   
   # Use React Developer Tools
   # Install browser extension
   ```

### Logging

1. **Backend Logs**
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

2. **Frontend Logs**
   ```javascript
   // Use browser console
   console.log('Debug:', data);
   
   // Use React DevTools
   // Install browser extension
   ```

## Continuous Integration

### GitHub Actions

Create `.github/workflows/test.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
      - name: Run tests
        run: |
          cd backend
          pytest --cov=app

  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Node.js
        uses: actions/setup-node@v2
        with:
          node-version: '16'
      - name: Install dependencies
        run: |
          cd frontend
          npm install
      - name: Run tests
        run: |
          cd frontend
          npm test -- --coverage --watchAll=false
```

## Test Data Management

### Sample Data

Use the provided sample data scripts:

```bash
# Backend sample data
cd backend
python scripts/create_sample_data.py

# Frontend sample data
cd frontend
npm run seed-data
```

### Database Reset

```bash
# Reset test database
cd backend
python scripts/reset_database.py

# Reset with sample data
python scripts/reset_database.py --with-sample-data
```

## Best Practices

1. **Write Tests First** (TDD)
2. **Test Edge Cases**
3. **Use Descriptive Test Names**
4. **Keep Tests Independent**
5. **Mock External Dependencies**
6. **Test Error Conditions**
7. **Maintain Test Data**
8. **Regular Test Reviews**

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [React Testing Library](https://testing-library.com/docs/react-testing-library/intro/)
- [Jest Documentation](https://jestjs.io/docs/getting-started)
- [Postman Testing](https://learning.postman.com/docs/writing-scripts/test-scripts/)
- [Artillery Load Testing](https://artillery.io/docs/)

---

For questions or issues, please refer to the main README.md or create an issue in the project repository.
