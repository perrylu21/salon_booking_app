"""
Salon Booking System - Model Tests
Unit tests for database models and their methods.
"""

import pytest
from datetime import datetime, date, time, timedelta
from decimal import Decimal
from app import create_app, db
from app.models import Member, Employee, Service, Booking, Schedule, Transaction, Voucher, Tag, MemberTag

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
def sample_member(app):
    """Create a sample member for testing."""
    with app.app_context():
        member = Member(
            name='Test Member',
            phone='0912345678',
            email='test@example.com',
            birthday=date(1990, 1, 1),
            gender='Female',
            membership_level='Gold',
            stored_value=Decimal('1000.00'),
            loyalty_points=100
        )
        db.session.add(member)
        db.session.commit()
        return member

@pytest.fixture
def sample_employee(app):
    """Create a sample employee for testing."""
    with app.app_context():
        employee = Employee(
            name='Test Employee',
            phone='0987654321',
            email='employee@example.com',
            employee_id='EMP001',
            role='Senior Stylist',
            department='Hair',
            hire_date=date(2023, 1, 1),
            hourly_rate=Decimal('25.00'),
            commission_rate=Decimal('0.1'),
            is_active=True,
            is_available=True
        )
        db.session.add(employee)
        db.session.commit()
        return employee

@pytest.fixture
def sample_service(app):
    """Create a sample service for testing."""
    with app.app_context():
        service = Service(
            name='Haircut',
            description='Professional haircut service',
            category='Hair',
            price=Decimal('800.00'),
            duration_minutes=45,
            is_active=True
        )
        db.session.add(service)
        db.session.commit()
        return service

class TestMemberModel:
    """Test cases for Member model."""
    
    def test_create_member(self, app):
        """Test creating a new member."""
        with app.app_context():
            member = Member(
                name='John Doe',
                phone='0912345678',
                email='john@example.com',
                membership_level='Bronze'
            )
            db.session.add(member)
            db.session.commit()
            
            assert member.id is not None
            assert member.name == 'John Doe'
            assert member.phone == '0912345678'
            assert member.membership_level == 'Bronze'
            assert member.stored_value == 0
            assert member.loyalty_points == 0
            assert member.is_active == True
    
    def test_member_add_stored_value(self, app, sample_member):
        """Test adding stored value to member."""
        with app.app_context():
            initial_value = sample_member.stored_value
            amount = Decimal('500.00')
            
            sample_member.add_stored_value(amount, 'Test deposit')
            
            assert sample_member.stored_value == initial_value + amount
            
            # Check transaction was created
            transaction = Transaction.query.filter_by(
                member_id=sample_member.id,
                type='stored_value_add'
            ).first()
            assert transaction is not None
            assert transaction.amount == amount
    
    def test_member_deduct_stored_value(self, app, sample_member):
        """Test deducting stored value from member."""
        with app.app_context():
            initial_value = sample_member.stored_value
            amount = Decimal('200.00')
            
            sample_member.deduct_stored_value(amount, 'Test payment')
            
            assert sample_member.stored_value == initial_value - amount
            
            # Check transaction was created
            transaction = Transaction.query.filter_by(
                member_id=sample_member.id,
                type='stored_value_deduct'
            ).first()
            assert transaction is not None
            assert transaction.amount == -amount
    
    def test_member_deduct_insufficient_funds(self, app, sample_member):
        """Test deducting more stored value than available."""
        with app.app_context():
            amount = sample_member.stored_value + Decimal('100.00')
            
            with pytest.raises(ValueError, match='Insufficient stored value'):
                sample_member.deduct_stored_value(amount, 'Test payment')
    
    def test_member_add_loyalty_points(self, app, sample_member):
        """Test adding loyalty points to member."""
        with app.app_context():
            initial_points = sample_member.loyalty_points
            points = 50
            
            sample_member.add_loyalty_points(points, 'Test points')
            
            assert sample_member.loyalty_points == initial_points + points

class TestEmployeeModel:
    """Test cases for Employee model."""
    
    def test_create_employee(self, app):
        """Test creating a new employee."""
        with app.app_context():
            employee = Employee(
                name='Jane Smith',
                phone='0987654321',
                employee_id='EMP002',
                role='Stylist',
                department='Hair',
                hire_date=date(2023, 1, 1),
                hourly_rate=Decimal('20.00')
            )
            db.session.add(employee)
            db.session.commit()
            
            assert employee.id is not None
            assert employee.name == 'Jane Smith'
            assert employee.role == 'Stylist'
            assert employee.is_active == True
            assert employee.is_available == True
    
    def test_employee_skills_list(self, app, sample_employee):
        """Test employee skills list methods."""
        with app.app_context():
            skills = ['Haircut', 'Coloring', 'Styling']
            sample_employee.set_skills_list(skills)
            
            assert sample_employee.get_skills_list() == skills
    
    def test_employee_days_off_list(self, app, sample_employee):
        """Test employee days off list methods."""
        with app.app_context():
            days_off = ['Sunday', 'Monday']
            sample_employee.set_days_off_list(days_off)
            
            assert sample_employee.get_days_off_list() == days_off
    
    def test_employee_availability_on_day(self, app, sample_employee):
        """Test employee availability on specific day."""
        with app.app_context():
            # Test available day
            assert sample_employee.is_available_on_day('Monday') == True
            
            # Set days off
            sample_employee.set_days_off_list(['Sunday'])
            assert sample_employee.is_available_on_day('Sunday') == False
            assert sample_employee.is_available_on_day('Monday') == True

class TestServiceModel:
    """Test cases for Service model."""
    
    def test_create_service(self, app):
        """Test creating a new service."""
        with app.app_context():
            service = Service(
                name='Hair Coloring',
                description='Full hair coloring service',
                category='Hair',
                price=Decimal('3000.00'),
                duration_minutes=120,
                is_active=True
            )
            db.session.add(service)
            db.session.commit()
            
            assert service.id is not None
            assert service.name == 'Hair Coloring'
            assert service.price == Decimal('3000.00')
            assert service.duration_minutes == 120
    
    def test_service_duration_hours(self, app, sample_service):
        """Test service duration in hours."""
        with app.app_context():
            assert sample_service.get_duration_hours() == 0.75  # 45 minutes = 0.75 hours
    
    def test_service_required_skills_list(self, app, sample_service):
        """Test service required skills list methods."""
        with app.app_context():
            skills = ['Haircut', 'Styling']
            sample_service.set_required_skills_list(skills)
            
            assert sample_service.get_required_skills_list() == skills
    
    def test_service_availability_for_employee(self, app, sample_service, sample_employee):
        """Test service availability for specific employee."""
        with app.app_context():
            # Service should be available for employee
            assert sample_service.is_available_for_employee(sample_employee) == True
            
            # Set required skills that employee doesn't have
            sample_service.set_required_skills_list(['Advanced Coloring'])
            sample_employee.set_skills_list(['Haircut'])
            
            assert sample_service.is_available_for_employee(sample_employee) == False

class TestBookingModel:
    """Test cases for Booking model."""
    
    def test_create_booking(self, app, sample_member, sample_employee, sample_service):
        """Test creating a new booking."""
        with app.app_context():
            booking = Booking(
                member_id=sample_member.id,
                employee_id=sample_employee.id,
                service_id=sample_service.id,
                appointment_date=date.today(),
                appointment_time=time(10, 0),
                duration_minutes=sample_service.duration_minutes,
                total_price=sample_service.price,
                final_price=sample_service.price,
                payment_method='cash'
            )
            db.session.add(booking)
            db.session.commit()
            
            assert booking.id is not None
            assert booking.status == 'scheduled'
            assert booking.payment_status == 'pending'
    
    def test_booking_appointment_datetime(self, app, sample_member, sample_employee, sample_service):
        """Test booking appointment datetime property."""
        with app.app_context():
            appointment_date = date(2024, 1, 15)
            appointment_time = time(14, 30)
            
            booking = Booking(
                member_id=sample_member.id,
                employee_id=sample_employee.id,
                service_id=sample_service.id,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                duration_minutes=45,
                total_price=Decimal('800.00'),
                final_price=Decimal('800.00')
            )
            
            expected_datetime = datetime.combine(appointment_date, appointment_time)
            assert booking.appointment_datetime == expected_datetime
    
    def test_booking_end_datetime(self, app, sample_member, sample_employee, sample_service):
        """Test booking end datetime property."""
        with app.app_context():
            appointment_date = date(2024, 1, 15)
            appointment_time = time(14, 30)
            duration_minutes = 45
            
            booking = Booking(
                member_id=sample_member.id,
                employee_id=sample_employee.id,
                service_id=sample_service.id,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                duration_minutes=duration_minutes,
                total_price=Decimal('800.00'),
                final_price=Decimal('800.00')
            )
            
            expected_end = datetime.combine(appointment_date, appointment_time) + timedelta(minutes=duration_minutes)
            assert booking.end_datetime == expected_end
    
    def test_booking_confirm(self, app, sample_member, sample_employee, sample_service):
        """Test booking confirmation."""
        with app.app_context():
            booking = Booking(
                member_id=sample_member.id,
                employee_id=sample_employee.id,
                service_id=sample_service.id,
                appointment_date=date.today(),
                appointment_time=time(10, 0),
                duration_minutes=45,
                total_price=Decimal('800.00'),
                final_price=Decimal('800.00')
            )
            db.session.add(booking)
            db.session.commit()
            
            booking.confirm()
            
            assert booking.status == 'confirmed'
            assert booking.confirmed_at is not None
    
    def test_booking_cancel(self, app, sample_member, sample_employee, sample_service):
        """Test booking cancellation."""
        with app.app_context():
            booking = Booking(
                member_id=sample_member.id,
                employee_id=sample_employee.id,
                service_id=sample_service.id,
                appointment_date=date.today() + timedelta(days=1),
                appointment_time=time(10, 0),
                duration_minutes=45,
                total_price=Decimal('800.00'),
                final_price=Decimal('800.00')
            )
            db.session.add(booking)
            db.session.commit()
            
            booking.cancel('Customer request', Decimal('50.00'))
            
            assert booking.status == 'cancelled'
            assert booking.cancelled_at is not None
            assert booking.cancellation_reason == 'Customer request'
            assert booking.cancellation_fee == Decimal('50.00')
    
    def test_booking_calculate_discount(self, app, sample_member, sample_employee, sample_service):
        """Test booking discount calculation."""
        with app.app_context():
            booking = Booking(
                member_id=sample_member.id,
                employee_id=sample_employee.id,
                service_id=sample_service.id,
                appointment_date=date.today(),
                appointment_time=time(10, 0),
                duration_minutes=45,
                total_price=Decimal('800.00'),
                final_price=Decimal('800.00')
            )
            
            # Test percentage discount
            booking.calculate_discount(discount_percentage=10)
            assert booking.discount_amount == Decimal('80.00')
            assert booking.final_price == Decimal('720.00')
            
            # Test amount discount
            booking.calculate_discount(discount_amount=Decimal('50.00'))
            assert booking.discount_amount == Decimal('50.00')
            assert booking.final_price == Decimal('750.00')

class TestScheduleModel:
    """Test cases for Schedule model."""
    
    def test_create_schedule(self, app, sample_employee):
        """Test creating a new schedule."""
        with app.app_context():
            schedule = Schedule(
                employee_id=sample_employee.id,
                day_of_week='Monday',
                start_time=time(9, 0),
                end_time=time(17, 0),
                week_start_date=date(2024, 1, 1),
                week_end_date=date(2024, 1, 7),
                is_active=True
            )
            db.session.add(schedule)
            db.session.commit()
            
            assert schedule.id is not None
            assert schedule.day_of_week == 'Monday'
            assert schedule.start_time == time(9, 0)
            assert schedule.end_time == time(17, 0)
    
    def test_schedule_total_hours(self, app, sample_employee):
        """Test schedule total hours calculation."""
        with app.app_context():
            schedule = Schedule(
                employee_id=sample_employee.id,
                day_of_week='Monday',
                start_time=time(9, 0),
                end_time=time(17, 0),
                week_start_date=date(2024, 1, 1),
                week_end_date=date(2024, 1, 7),
                break_duration_minutes=60
            )
            
            # 8 hours - 1 hour break = 7 hours
            assert schedule.total_hours == 7.0
    
    def test_schedule_time_in_shift(self, app, sample_employee):
        """Test checking if time is within shift."""
        with app.app_context():
            schedule = Schedule(
                employee_id=sample_employee.id,
                day_of_week='Monday',
                start_time=time(9, 0),
                end_time=time(17, 0),
                week_start_date=date(2024, 1, 1),
                week_end_date=date(2024, 1, 7)
            )
            
            assert schedule.is_time_in_shift(time(10, 0)) == True
            assert schedule.is_time_in_shift(time(8, 0)) == False
            assert schedule.is_time_in_shift(time(18, 0)) == False
    
    def test_schedule_break_times(self, app, sample_employee):
        """Test schedule break times calculation."""
        with app.app_context():
            schedule = Schedule(
                employee_id=sample_employee.id,
                day_of_week='Monday',
                start_time=time(9, 0),
                end_time=time(17, 0),
                week_start_date=date(2024, 1, 1),
                week_end_date=date(2024, 1, 7),
                break_start_time=time(12, 0),
                break_duration_minutes=60
            )
            
            break_start, break_end = schedule.get_break_times()
            assert break_start == time(12, 0)
            assert break_end == time(13, 0)
    
    def test_schedule_available_at_time(self, app, sample_employee):
        """Test checking if employee is available at specific time."""
        with app.app_context():
            schedule = Schedule(
                employee_id=sample_employee.id,
                day_of_week='Monday',
                start_time=time(9, 0),
                end_time=time(17, 0),
                week_start_date=date(2024, 1, 1),
                week_end_date=date(2024, 1, 7),
                break_start_time=time(12, 0),
                break_duration_minutes=60
            )
            
            assert schedule.is_available_at_time(time(10, 0)) == True
            assert schedule.is_available_at_time(time(12, 30)) == False  # During break
            assert schedule.is_available_at_time(time(8, 0)) == False  # Before shift

class TestVoucherModel:
    """Test cases for Voucher model."""
    
    def test_create_voucher(self, app, sample_member, sample_service):
        """Test creating a new voucher."""
        with app.app_context():
            voucher = Voucher(
                member_id=sample_member.id,
                service_id=sample_service.id,
                voucher_code='VOUCHER001',
                voucher_type='value',
                original_value=Decimal('500.00'),
                remaining_value=Decimal('500.00'),
                expiry_date=date.today() + timedelta(days=30)
            )
            db.session.add(voucher)
            db.session.commit()
            
            assert voucher.id is not None
            assert voucher.voucher_code == 'VOUCHER001'
            assert voucher.voucher_type == 'value'
            assert voucher.is_valid() == True
    
    def test_voucher_validation(self, app, sample_member):
        """Test voucher validation logic."""
        with app.app_context():
            # Valid voucher
            valid_voucher = Voucher(
                member_id=sample_member.id,
                voucher_code='VALID001',
                voucher_type='value',
                original_value=Decimal('100.00'),
                remaining_value=Decimal('100.00'),
                is_active=True
            )
            assert valid_voucher.is_valid() == True
            
            # Expired voucher
            expired_voucher = Voucher(
                member_id=sample_member.id,
                voucher_code='EXPIRED001',
                voucher_type='value',
                original_value=Decimal('100.00'),
                remaining_value=Decimal('100.00'),
                expiry_date=date.today() - timedelta(days=1),
                is_active=True
            )
            assert expired_voucher.is_valid() == False
            
            # Used up voucher
            used_voucher = Voucher(
                member_id=sample_member.id,
                voucher_code='USED001',
                voucher_type='value',
                original_value=Decimal('100.00'),
                remaining_value=Decimal('0.00'),
                is_active=True
            )
            assert used_voucher.is_valid() == False
    
    def test_voucher_use(self, app, sample_member):
        """Test using a voucher."""
        with app.app_context():
            voucher = Voucher(
                member_id=sample_member.id,
                voucher_code='USE001',
                voucher_type='value',
                original_value=Decimal('100.00'),
                remaining_value=Decimal('100.00'),
                is_active=True
            )
            db.session.add(voucher)
            db.session.commit()
            
            amount = Decimal('50.00')
            voucher.use_voucher(amount, 'Test usage')
            
            assert voucher.remaining_value == Decimal('50.00')
            assert voucher.times_used == 1
            
            # Check transaction was created
            transaction = Transaction.query.filter_by(
                member_id=sample_member.id,
                type='voucher_use'
            ).first()
            assert transaction is not None
            assert transaction.amount == -amount

if __name__ == '__main__':
    pytest.main([__file__])
