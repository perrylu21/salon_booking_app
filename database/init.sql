-- Salon Booking System Database Initialization Script
-- This script creates the database schema and initial data

-- Create database (run this separately if needed)
-- CREATE DATABASE salon_booking;

-- Connect to the database
-- \c salon_booking;

-- Enable UUID extension for generating unique IDs
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create tables (these will be created by SQLAlchemy, but here for reference)

-- Members table
CREATE TABLE IF NOT EXISTS members (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE,
    birthday DATE,
    gender VARCHAR(10),
    membership_level VARCHAR(20) DEFAULT 'Bronze' CHECK (membership_level IN ('Bronze', 'Silver', 'Gold', 'Platinum')),
    join_date DATE DEFAULT CURRENT_DATE,
    total_spent DECIMAL(10,2) DEFAULT 0 CHECK (total_spent >= 0),
    stored_value DECIMAL(10,2) DEFAULT 0 CHECK (stored_value >= 0),
    loyalty_points INTEGER DEFAULT 0 CHECK (loyalty_points >= 0),
    is_active BOOLEAN DEFAULT TRUE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tags table
CREATE TABLE IF NOT EXISTS tags (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    color VARCHAR(7) DEFAULT '#3B82F6',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Member tags junction table
CREATE TABLE IF NOT EXISTS member_tags (
    id SERIAL PRIMARY KEY,
    member_id INTEGER REFERENCES members(id) ON DELETE CASCADE,
    tag_id INTEGER REFERENCES tags(id) ON DELETE CASCADE,
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    assigned_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(member_id, tag_id)
);

-- Employees table
CREATE TABLE IF NOT EXISTS employees (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE,
    employee_id VARCHAR(20) UNIQUE NOT NULL,
    role VARCHAR(50) NOT NULL,
    department VARCHAR(50),
    hire_date DATE NOT NULL,
    hourly_rate DECIMAL(8,2) CHECK (hourly_rate >= 0),
    commission_rate DECIMAL(5,4) CHECK (commission_rate >= 0 AND commission_rate <= 1),
    max_hours_per_week INTEGER DEFAULT 40 CHECK (max_hours_per_week > 0),
    is_active BOOLEAN DEFAULT TRUE,
    is_available BOOLEAN DEFAULT TRUE,
    preferred_start_time TIME,
    preferred_end_time TIME,
    days_off VARCHAR(20),
    skills TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Services table
CREATE TABLE IF NOT EXISTS services (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    category VARCHAR(50) NOT NULL,
    price DECIMAL(8,2) NOT NULL CHECK (price >= 0),
    duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0),
    is_active BOOLEAN DEFAULT TRUE,
    requires_consultation BOOLEAN DEFAULT FALSE,
    max_participants INTEGER DEFAULT 1 CHECK (max_participants > 0),
    required_skills TEXT,
    age_restriction INTEGER,
    gender_restriction VARCHAR(20),
    preparation_notes TEXT,
    aftercare_notes TEXT,
    image_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Bookings table
CREATE TABLE IF NOT EXISTS bookings (
    id SERIAL PRIMARY KEY,
    member_id INTEGER REFERENCES members(id) ON DELETE CASCADE,
    employee_id INTEGER REFERENCES employees(id) ON DELETE CASCADE,
    service_id INTEGER REFERENCES services(id) ON DELETE CASCADE,
    appointment_date DATE NOT NULL,
    appointment_time TIME NOT NULL,
    duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0),
    status VARCHAR(20) DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'confirmed', 'in_progress', 'completed', 'cancelled', 'no_show')),
    notes TEXT,
    total_price DECIMAL(8,2) NOT NULL CHECK (total_price >= 0),
    discount_amount DECIMAL(8,2) DEFAULT 0 CHECK (discount_amount >= 0),
    final_price DECIMAL(8,2) NOT NULL CHECK (final_price >= 0),
    payment_method VARCHAR(20),
    payment_status VARCHAR(20) DEFAULT 'pending' CHECK (payment_status IN ('pending', 'paid', 'refunded')),
    paid_at TIMESTAMP,
    confirmed_at TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    cancelled_at TIMESTAMP,
    cancellation_reason VARCHAR(255),
    cancellation_fee DECIMAL(8,2) DEFAULT 0 CHECK (cancellation_fee >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Schedules table
CREATE TABLE IF NOT EXISTS schedules (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER REFERENCES employees(id) ON DELETE CASCADE,
    day_of_week VARCHAR(10) NOT NULL CHECK (day_of_week IN ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday')),
    start_time TIME NOT NULL,
    end_time TIME NOT NULL CHECK (end_time > start_time),
    week_start_date DATE NOT NULL,
    week_end_date DATE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    notes TEXT,
    break_duration_minutes INTEGER DEFAULT 0 CHECK (break_duration_minutes >= 0),
    break_start_time TIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Transactions table
CREATE TABLE IF NOT EXISTS transactions (
    id SERIAL PRIMARY KEY,
    member_id INTEGER REFERENCES members(id) ON DELETE CASCADE,
    booking_id INTEGER REFERENCES bookings(id) ON DELETE SET NULL,
    type VARCHAR(30) NOT NULL CHECK (type IN ('payment', 'refund', 'stored_value_add', 'stored_value_deduct', 'voucher_purchase', 'voucher_use', 'commission', 'adjustment')),
    amount DECIMAL(10,2) NOT NULL,
    description VARCHAR(255) NOT NULL,
    payment_method VARCHAR(20),
    payment_reference VARCHAR(100),
    status VARCHAR(20) DEFAULT 'completed' CHECK (status IN ('pending', 'completed', 'failed', 'cancelled')),
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    created_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Vouchers table
CREATE TABLE IF NOT EXISTS vouchers (
    id SERIAL PRIMARY KEY,
    member_id INTEGER REFERENCES members(id) ON DELETE CASCADE,
    service_id INTEGER REFERENCES services(id) ON DELETE SET NULL,
    voucher_code VARCHAR(50) UNIQUE NOT NULL,
    voucher_type VARCHAR(20) NOT NULL CHECK (voucher_type IN ('service', 'value', 'percentage')),
    original_value DECIMAL(8,2) NOT NULL CHECK (original_value > 0),
    remaining_value DECIMAL(8,2) NOT NULL CHECK (remaining_value >= 0),
    issued_date DATE DEFAULT CURRENT_DATE,
    expiry_date DATE,
    is_active BOOLEAN DEFAULT TRUE,
    times_used INTEGER DEFAULT 0 CHECK (times_used >= 0),
    max_uses INTEGER DEFAULT 1 CHECK (max_uses > 0),
    description VARCHAR(255),
    notes TEXT,
    created_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_bookings_member_id ON bookings(member_id);
CREATE INDEX IF NOT EXISTS idx_bookings_employee_id ON bookings(employee_id);
CREATE INDEX IF NOT EXISTS idx_bookings_service_id ON bookings(service_id);
CREATE INDEX IF NOT EXISTS idx_bookings_appointment_date ON bookings(appointment_date);
CREATE INDEX IF NOT EXISTS idx_bookings_status ON bookings(status);
CREATE INDEX IF NOT EXISTS idx_schedules_employee_id ON schedules(employee_id);
CREATE INDEX IF NOT EXISTS idx_schedules_day_of_week ON schedules(day_of_week);
CREATE INDEX IF NOT EXISTS idx_schedules_week_start_date ON schedules(week_start_date);
CREATE INDEX IF NOT EXISTS idx_transactions_member_id ON transactions(member_id);
CREATE INDEX IF NOT EXISTS idx_transactions_booking_id ON transactions(booking_id);
CREATE INDEX IF NOT EXISTS idx_member_tags_member_id ON member_tags(member_id);
CREATE INDEX IF NOT EXISTS idx_member_tags_tag_id ON member_tags(tag_id);

-- Insert sample data
INSERT INTO services (name, description, category, price, duration_minutes, is_active) VALUES
('Haircut', 'Professional haircut service', 'Hair', 800.00, 45, TRUE),
('Hair Coloring', 'Full hair coloring service', 'Hair', 3000.00, 120, TRUE),
('Hair Treatment', 'Deep conditioning treatment', 'Hair', 1200.00, 60, TRUE),
('Manicure', 'Basic manicure service', 'Nails', 500.00, 30, TRUE),
('Pedicure', 'Basic pedicure service', 'Nails', 600.00, 45, TRUE),
('Facial', 'Deep cleansing facial', 'Beauty', 1500.00, 90, TRUE);

INSERT INTO employees (name, phone, email, employee_id, role, department, hire_date, hourly_rate, is_active, is_available) VALUES
('Amy Chen', '0912-345-678', 'amy@salon.com', 'EMP001', 'Senior Stylist', 'Hair', '2023-01-15', 25.00, TRUE, TRUE),
('Ben Wang', '0987-654-321', 'ben@salon.com', 'EMP002', 'Assistant', 'Hair', '2023-03-01', 15.00, TRUE, TRUE),
('Cindy Lin', '0955-123-456', 'cindy@salon.com', 'EMP003', 'Stylist', 'Hair', '2023-02-10', 20.00, TRUE, TRUE),
('David Kim', '0933-789-012', 'david@salon.com', 'EMP004', 'Nail Technician', 'Nails', '2023-04-01', 18.00, TRUE, TRUE),
('Emma Liu', '0966-456-789', 'emma@salon.com', 'EMP005', 'Beauty Therapist', 'Beauty', '2023-05-01', 22.00, TRUE, TRUE);

INSERT INTO members (name, phone, email, birthday, gender, membership_level, stored_value, loyalty_points, is_active) VALUES
('Alice Johnson', '0911-111-111', 'alice@email.com', '1990-05-15', 'Female', 'Gold', 2000.00, 500, TRUE),
('Bob Smith', '0922-222-222', 'bob@email.com', '1985-08-20', 'Male', 'Silver', 500.00, 100, TRUE),
('Carol Davis', '0933-333-333', 'carol@email.com', '1992-12-10', 'Female', 'Bronze', 0.00, 0, TRUE),
('David Wilson', '0944-444-444', 'david@email.com', '1988-03-25', 'Male', 'Platinum', 5000.00, 1000, TRUE);

INSERT INTO tags (name, description, color, is_active) VALUES
('High Value', 'High spending customers', '#FF6B6B', TRUE),
('Frequent Visitor', 'Regular customers', '#4ECDC4', TRUE),
('New Customer', 'First-time customers', '#45B7D1', TRUE),
('VIP', 'Very Important Customers', '#96CEB4', TRUE),
('Birthday Month', 'Customers with birthdays this month', '#FFEAA7', TRUE);

-- Insert sample schedules
INSERT INTO schedules (employee_id, day_of_week, start_time, end_time, week_start_date, week_end_date, is_active) VALUES
(1, 'Monday', '09:00', '17:00', '2024-01-01', '2024-01-07', TRUE),
(1, 'Tuesday', '09:00', '17:00', '2024-01-01', '2024-01-07', TRUE),
(1, 'Wednesday', '09:00', '17:00', '2024-01-01', '2024-01-07', TRUE),
(1, 'Thursday', '09:00', '17:00', '2024-01-01', '2024-01-07', TRUE),
(1, 'Friday', '09:00', '17:00', '2024-01-01', '2024-01-07', TRUE),
(2, 'Monday', '10:00', '18:00', '2024-01-01', '2024-01-07', TRUE),
(2, 'Tuesday', '10:00', '18:00', '2024-01-01', '2024-01-07', TRUE),
(2, 'Wednesday', '10:00', '18:00', '2024-01-01', '2024-01-07', TRUE),
(2, 'Thursday', '10:00', '18:00', '2024-01-01', '2024-01-07', TRUE),
(2, 'Friday', '10:00', '18:00', '2024-01-01', '2024-01-07', TRUE);

-- Insert sample bookings
INSERT INTO bookings (member_id, employee_id, service_id, appointment_date, appointment_time, duration_minutes, status, total_price, final_price, payment_method, payment_status) VALUES
(1, 1, 1, '2024-01-15', '10:00', 45, 'completed', 800.00, 800.00, 'card', 'paid'),
(2, 2, 2, '2024-01-16', '14:00', 120, 'scheduled', 3000.00, 3000.00, 'stored_value', 'pending'),
(3, 1, 3, '2024-01-17', '11:00', 60, 'confirmed', 1200.00, 1200.00, 'cash', 'pending'),
(4, 3, 1, '2024-01-18', '15:00', 45, 'scheduled', 800.00, 800.00, 'card', 'pending');

-- Insert sample transactions
INSERT INTO transactions (member_id, booking_id, type, amount, description, payment_method, status) VALUES
(1, 1, 'payment', 800.00, 'Payment for haircut service', 'card', 'completed'),
(2, 2, 'stored_value_deduct', -3000.00, 'Used stored value for hair coloring', 'stored_value', 'completed'),
(1, NULL, 'stored_value_add', 2000.00, 'Initial stored value', 'card', 'completed'),
(4, NULL, 'stored_value_add', 5000.00, 'Initial stored value', 'card', 'completed');

-- Insert sample member tags
INSERT INTO member_tags (member_id, tag_id, assigned_by) VALUES
(1, 1, 'System'), -- Alice is High Value
(1, 2, 'System'), -- Alice is Frequent Visitor
(2, 2, 'System'), -- Bob is Frequent Visitor
(3, 3, 'System'), -- Carol is New Customer
(4, 1, 'System'), -- David is High Value
(4, 4, 'System'); -- David is VIP

-- Create a function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers to automatically update updated_at
CREATE TRIGGER update_members_updated_at BEFORE UPDATE ON members FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_employees_updated_at BEFORE UPDATE ON employees FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_services_updated_at BEFORE UPDATE ON services FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_bookings_updated_at BEFORE UPDATE ON bookings FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_schedules_updated_at BEFORE UPDATE ON schedules FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_transactions_updated_at BEFORE UPDATE ON transactions FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_vouchers_updated_at BEFORE UPDATE ON vouchers FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_tags_updated_at BEFORE UPDATE ON tags FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_member_tags_updated_at BEFORE UPDATE ON member_tags FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Grant permissions (adjust as needed for your setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO salon_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO salon_user;

COMMIT;
