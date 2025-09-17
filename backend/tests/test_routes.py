"""
Salon Booking System - Route Tests
Unit tests for API routes and endpoints.
"""

import pytest
import json
from datetime import datetime, date, time, timedelta
from decimal import Decimal
from app import create_app, db
from app.models import Member, Employee, Service, Booking, Schedule, Transaction, Voucher, Tag

@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'SQLALCHEMY_TRACK_MODIFICATIONS': False
    })
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture
def sample_data(app):
    """Create sample data for testing."""
    with app.app_context():
        # Create member
        member = Member(
            name='Test Member',
            phone='0912345678',
            email='test@example.com',
            membership_level='Gold',
            stored_value=Decimal('1000.00'),
            loyalty_points=100
        )
        db.session.add(member)
        
        # Create employee
        employee = Employee(
            name='Test Employee',
            phone='0987654321',
            email='employee@example.com',
            employee_id='EMP001',
            role='Senior Stylist',
            department='Hair',
            hire_date=date(2023, 1, 1),
            hourly_rate=Decimal('25.00'),
            is_active=True,
            is_available=True
        )
        db.session.add(employee)
        
        # Create service
        service = Service(
            name='Haircut',
            description='Professional haircut service',
            category='Hair',
            price=Decimal('800.00'),
            duration_minutes=45,
            is_active=True
        )
        db.session.add(service)
        
        # Create tag
        tag = Tag(
            name='VIP',
            description='Very Important Customer',
            color='#FFD700'
        )
        db.session.add(tag)
        
        db.session.commit()
        
        return {
            'member': member,
            'employee': employee,
            'service': service,
            'tag': tag
        }

class TestHealthEndpoint:
    """Test cases for health check endpoint."""
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get('/api/health')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert 'Salon Booking System API is running' in data['message']

class TestBookingRoutes:
    """Test cases for booking routes."""
    
    def test_get_bookings(self, client, sample_data):
        """Test getting all bookings."""
        response = client.get('/api/bookings/')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'data' in data
        assert 'count' in data
    
    def test_create_booking(self, client, sample_data):
        """Test creating a new booking."""
        booking_data = {
            'member_id': sample_data['member'].id,
            'employee_id': sample_data['employee'].id,
            'service_id': sample_data['service'].id,
            'appointment_date': '2024-01-15',
            'appointment_time': '10:00',
            'notes': 'Test booking'
        }
        
        response = client.post('/api/bookings/', json=booking_data)
        assert response.status_code == 201
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'Booking created successfully' in data['message']
        assert data['data']['member_id'] == sample_data['member'].id
    
    def test_create_booking_invalid_data(self, client, sample_data):
        """Test creating booking with invalid data."""
        booking_data = {
            'member_id': sample_data['member'].id,
            'employee_id': sample_data['employee'].id,
            # Missing service_id
            'appointment_date': '2024-01-15',
            'appointment_time': '10:00'
        }
        
        response = client.post('/api/bookings/', json=booking_data)
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'Missing required field' in data['error']
    
    def test_get_booking_by_id(self, client, sample_data):
        """Test getting booking by ID."""
        # First create a booking
        booking_data = {
            'member_id': sample_data['member'].id,
            'employee_id': sample_data['employee'].id,
            'service_id': sample_data['service'].id,
            'appointment_date': '2024-01-15',
            'appointment_time': '10:00'
        }
        
        create_response = client.post('/api/bookings/', json=booking_data)
        booking_id = json.loads(create_response.data)['data']['id']
        
        # Get the booking
        response = client.get(f'/api/bookings/{booking_id}')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['id'] == booking_id
    
    def test_confirm_booking(self, client, sample_data):
        """Test confirming a booking."""
        # Create a booking
        booking_data = {
            'member_id': sample_data['member'].id,
            'employee_id': sample_data['employee'].id,
            'service_id': sample_data['service'].id,
            'appointment_date': '2024-01-15',
            'appointment_time': '10:00'
        }
        
        create_response = client.post('/api/bookings/', json=booking_data)
        booking_id = json.loads(create_response.data)['data']['id']
        
        # Confirm the booking
        response = client.post(f'/api/bookings/{booking_id}/confirm')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['status'] == 'confirmed'
    
    def test_cancel_booking(self, client, sample_data):
        """Test cancelling a booking."""
        # Create a booking
        booking_data = {
            'member_id': sample_data['member'].id,
            'employee_id': sample_data['employee'].id,
            'service_id': sample_data['service'].id,
            'appointment_date': (date.today() + timedelta(days=1)).strftime('%Y-%m-%d'),
            'appointment_time': '10:00'
        }
        
        create_response = client.post('/api/bookings/', json=booking_data)
        booking_id = json.loads(create_response.data)['data']['id']
        
        # Cancel the booking
        cancel_data = {
            'reason': 'Customer request',
            'cancellation_fee': 50.00
        }
        
        response = client.post(f'/api/bookings/{booking_id}/cancel', json=cancel_data)
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['status'] == 'cancelled'
    
    def test_get_availability(self, client, sample_data):
        """Test getting employee availability."""
        # Create a schedule for the employee
        schedule = Schedule(
            employee_id=sample_data['employee'].id,
            day_of_week='Monday',
            start_time=time(9, 0),
            end_time=time(17, 0),
            week_start_date=date(2024, 1, 1),
            week_end_date=date(2024, 1, 7),
            is_active=True
        )
        db.session.add(schedule)
        db.session.commit()
        
        response = client.get('/api/bookings/availability', query_string={
            'employee_id': sample_data['employee'].id,
            'date': '2024-01-01'  # Monday
        })
        
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'data' in data

class TestMemberRoutes:
    """Test cases for member routes."""
    
    def test_get_members(self, client, sample_data):
        """Test getting all members."""
        response = client.get('/api/members/')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert len(data['data']) >= 1
    
    def test_create_member(self, client):
        """Test creating a new member."""
        member_data = {
            'name': 'New Member',
            'phone': '0999888777',
            'email': 'new@example.com',
            'membership_level': 'Silver',
            'initial_stored_value': 500.00,
            'initial_loyalty_points': 50
        }
        
        response = client.post('/api/members/', json=member_data)
        assert response.status_code == 201
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['name'] == 'New Member'
        assert data['data']['stored_value'] == 500.00
    
    def test_add_stored_value(self, client, sample_data):
        """Test adding stored value to member."""
        add_data = {
            'amount': 200.00,
            'description': 'Test deposit'
        }
        
        response = client.post(
            f'/api/members/{sample_data["member"].id}/stored-value',
            json=add_data
        )
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'Added $200.0 to stored value' in data['message']
    
    def test_add_loyalty_points(self, client, sample_data):
        """Test adding loyalty points to member."""
        add_data = {
            'points': 25,
            'description': 'Test points'
        }
        
        response = client.post(
            f'/api/members/{sample_data["member"].id}/loyalty-points',
            json=add_data
        )
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'Added 25 loyalty points' in data['message']
    
    def test_add_member_tag(self, client, sample_data):
        """Test adding a tag to member."""
        tag_data = {
            'tag_name': 'VIP',
            'assigned_by': 'Test User'
        }
        
        response = client.post(
            f'/api/members/{sample_data["member"].id}/tags',
            json=tag_data
        )
        assert response.status_code == 201
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'Tag "VIP" added to member' in data['message']
    
    def test_get_member_transactions(self, client, sample_data):
        """Test getting member transactions."""
        response = client.get(f'/api/members/{sample_data["member"].id}/transactions')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'data' in data

class TestEmployeeRoutes:
    """Test cases for employee routes."""
    
    def test_get_employees(self, client, sample_data):
        """Test getting all employees."""
        response = client.get('/api/employees/')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert len(data['data']) >= 1
    
    def test_create_employee(self, client):
        """Test creating a new employee."""
        employee_data = {
            'name': 'New Employee',
            'phone': '0977666555',
            'email': 'newemp@example.com',
            'employee_id': 'EMP002',
            'role': 'Stylist',
            'department': 'Hair',
            'hire_date': '2023-01-01',
            'hourly_rate': 20.00,
            'skills': ['Haircut', 'Coloring'],
            'days_off': ['Sunday']
        }
        
        response = client.post('/api/employees/', json=employee_data)
        assert response.status_code == 201
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['name'] == 'New Employee'
    
    def test_get_employee_roles(self, client, sample_data):
        """Test getting employee roles."""
        response = client.get('/api/employees/roles')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'Senior Stylist' in data['data']
    
    def test_get_employee_departments(self, client, sample_data):
        """Test getting employee departments."""
        response = client.get('/api/employees/departments')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'Hair' in data['data']

class TestScheduleRoutes:
    """Test cases for schedule routes."""
    
    def test_get_schedules(self, client, sample_data):
        """Test getting all schedules."""
        response = client.get('/api/schedule/')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'data' in data
    
    def test_create_schedule(self, client, sample_data):
        """Test creating a new schedule."""
        schedule_data = {
            'employee_id': sample_data['employee'].id,
            'day_of_week': 'Tuesday',
            'start_time': '09:00',
            'end_time': '17:00',
            'week_start_date': '2024-01-01',
            'week_end_date': '2024-01-07',
            'break_duration_minutes': 60,
            'break_start_time': '12:00'
        }
        
        response = client.post('/api/schedule/', json=schedule_data)
        assert response.status_code == 201
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['day_of_week'] == 'Tuesday'
    
    def test_get_week_schedules(self, client, sample_data):
        """Test getting week schedules."""
        # Create a schedule first
        schedule = Schedule(
            employee_id=sample_data['employee'].id,
            day_of_week='Monday',
            start_time=time(9, 0),
            end_time=time(17, 0),
            week_start_date=date(2024, 1, 1),
            week_end_date=date(2024, 1, 7),
            is_active=True
        )
        db.session.add(schedule)
        db.session.commit()
        
        response = client.get('/api/schedule/week/2024-01-01')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'Monday' in data['data']

class TestReportRoutes:
    """Test cases for report routes."""
    
    def test_get_dashboard_data(self, client, sample_data):
        """Test getting dashboard data."""
        response = client.get('/api/reports/dashboard')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'revenue' in data['data']
        assert 'bookings' in data['data']
        assert 'members' in data['data']
    
    def test_get_revenue_report(self, client, sample_data):
        """Test getting revenue report."""
        response = client.get('/api/reports/revenue', query_string={
            'start_date': '2024-01-01',
            'end_date': '2024-01-31'
        })
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'revenue_data' in data['data']
    
    def test_get_service_report(self, client, sample_data):
        """Test getting service report."""
        response = client.get('/api/reports/services', query_string={
            'start_date': '2024-01-01',
            'end_date': '2024-01-31'
        })
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'services' in data['data']
    
    def test_export_csv(self, client, sample_data):
        """Test CSV export."""
        response = client.get('/api/reports/export/csv', query_string={
            'type': 'bookings',
            'start_date': '2024-01-01',
            'end_date': '2024-01-31'
        })
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'csv_content' in data['data']
        assert 'filename' in data['data']

if __name__ == '__main__':
    pytest.main([__file__])
