/**
 * Salon Booking System - Dashboard Page
 * Main dashboard with overview statistics and charts
 */

import React, { useEffect, useState } from 'react';
import { useBooking } from '../../contexts/BookingContext';
import { useMember } from '../../contexts/MemberContext';
import { useEmployee } from '../../contexts/EmployeeContext';
import { reportService } from '../../services/api';
import './Dashboard.css';

const Dashboard = () => {
  const { bookings, loadBookings } = useBooking();
  const { members, loadMembers } = useMember();
  const { employees, loadEmployees } = useEmployee();
  
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [dateRange, setDateRange] = useState({
    start: new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    end: new Date().toISOString().split('T')[0]
  });

  useEffect(() => {
    loadDashboardData();
    loadBookings();
    loadMembers();
    loadEmployees();
  }, [dateRange]);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      const data = await reportService.getDashboardData(
        dateRange.start,
        dateRange.end
      );
      setDashboardData(data.data);
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      scheduled: 'badge-info',
      confirmed: 'badge-warning',
      in_progress: 'badge-pink',
      completed: 'badge-success',
      cancelled: 'badge-error',
      no_show: 'badge-error'
    };
    return colors[status] || 'badge-info';
  };

  const getStatusText = (status) => {
    const texts = {
      scheduled: 'Scheduled',
      confirmed: 'Confirmed',
      in_progress: 'In Progress',
      completed: 'Completed',
      cancelled: 'Cancelled',
      no_show: 'No Show'
    };
    return texts[status] || status;
  };

  if (loading) {
    return (
      <div className="dashboard">
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard">
      {/* Header */}
      <div className="dashboard-header">
        <h1 className="dashboard-title">Dashboard</h1>
        <div className="date-range-selector">
          <label htmlFor="start-date">From:</label>
          <input
            id="start-date"
            type="date"
            value={dateRange.start}
            onChange={(e) => setDateRange(prev => ({ ...prev, start: e.target.value }))}
            className="form-input"
          />
          <label htmlFor="end-date">To:</label>
          <input
            id="end-date"
            type="date"
            value={dateRange.end}
            onChange={(e) => setDateRange(prev => ({ ...prev, end: e.target.value }))}
            className="form-input"
          />
        </div>
      </div>

      {/* Statistics Cards */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon">💰</div>
          <div className="stat-content">
            <h3 className="stat-title">Total Revenue</h3>
            <p className="stat-value">
              ${dashboardData?.revenue?.total?.toLocaleString() || '0'}
            </p>
            <p className="stat-subtitle">
              Avg: ${dashboardData?.revenue?.average_booking_value || '0'}
            </p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">📅</div>
          <div className="stat-content">
            <h3 className="stat-title">Total Bookings</h3>
            <p className="stat-value">{dashboardData?.bookings?.total || 0}</p>
            <p className="stat-subtitle">
              {dashboardData?.bookings?.conversion_rate || 0}% conversion
            </p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">✅</div>
          <div className="stat-content">
            <h3 className="stat-title">Completed</h3>
            <p className="stat-value">{dashboardData?.bookings?.completed || 0}</p>
            <p className="stat-subtitle">
              {dashboardData?.bookings?.cancelled || 0} cancelled
            </p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">👥</div>
          <div className="stat-content">
            <h3 className="stat-title">Active Members</h3>
            <p className="stat-value">{dashboardData?.members?.active || 0}</p>
            <p className="stat-subtitle">
              {dashboardData?.members?.new || 0} new this period
            </p>
          </div>
        </div>
      </div>

      {/* Recent Bookings */}
      <div className="dashboard-section">
        <div className="section-header">
          <h2 className="section-title">Recent Bookings</h2>
          <a href="/booking" className="btn btn-outline btn-sm">
            View All
          </a>
        </div>
        
        <div className="card">
          <div className="table-container">
            <table className="table">
              <thead>
                <tr>
                  <th>Date & Time</th>
                  <th>Member</th>
                  <th>Service</th>
                  <th>Employee</th>
                  <th>Status</th>
                  <th>Amount</th>
                </tr>
              </thead>
              <tbody>
                {bookings.slice(0, 5).map((booking) => (
                  <tr key={booking.id}>
                    <td>
                      <div className="booking-datetime">
                        <div className="booking-date">
                          {new Date(booking.appointment_date).toLocaleDateString()}
                        </div>
                        <div className="booking-time">
                          {booking.appointment_time}
                        </div>
                      </div>
                    </td>
                    <td>
                      <div className="member-info">
                        <div className="member-name">
                          {booking.member?.name || 'N/A'}
                        </div>
                        <div className="member-phone">
                          {booking.member?.phone || ''}
                        </div>
                      </div>
                    </td>
                    <td>
                      <div className="service-info">
                        <div className="service-name">
                          {booking.service?.name || 'N/A'}
                        </div>
                        <div className="service-duration">
                          {booking.duration_minutes} min
                        </div>
                      </div>
                    </td>
                    <td>
                      <div className="employee-name">
                        {booking.employee?.name || 'N/A'}
                      </div>
                    </td>
                    <td>
                      <span className={`badge ${getStatusColor(booking.status)}`}>
                        {getStatusText(booking.status)}
                      </span>
                    </td>
                    <td>
                      <div className="booking-amount">
                        ${booking.final_price?.toFixed(2) || '0.00'}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="dashboard-section">
        <h2 className="section-title">Quick Actions</h2>
        <div className="quick-actions">
          <a href="/booking" className="quick-action-card">
            <div className="quick-action-icon">📅</div>
            <div className="quick-action-content">
              <h3>New Booking</h3>
              <p>Create a new appointment</p>
            </div>
          </a>
          
          <a href="/members" className="quick-action-card">
            <div className="quick-action-icon">👤</div>
            <div className="quick-action-content">
              <h3>Add Member</h3>
              <p>Register a new customer</p>
            </div>
          </a>
          
          <a href="/schedule" className="quick-action-card">
            <div className="quick-action-icon">👥</div>
            <div className="quick-action-content">
              <h3>Manage Schedule</h3>
              <p>Update employee schedules</p>
            </div>
          </a>
          
          <a href="/reports" className="quick-action-card">
            <div className="quick-action-icon">📈</div>
            <div className="quick-action-content">
              <h3>View Reports</h3>
              <p>Analyze business performance</p>
            </div>
          </a>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
