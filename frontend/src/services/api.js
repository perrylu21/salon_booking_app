/**
 * Salon Booking System - API Service
 * Centralized API service for all backend communication
 */

import axios from 'axios';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:5000/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for adding auth tokens if needed
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for handling common errors
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    // Handle common errors
    if (error.response?.status === 401) {
      // Unauthorized - redirect to login or clear token
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    } else if (error.response?.status === 403) {
      // Forbidden
      console.error('Access forbidden');
    } else if (error.response?.status >= 500) {
      // Server error
      console.error('Server error:', error.response.data);
    }
    
    return Promise.reject(error);
  }
);

// API endpoints
export const API_ENDPOINTS = {
  // Health check
  health: '/health',
  
  // Bookings
  bookings: '/bookings',
  bookingById: (id) => `/bookings/${id}`,
  bookingAvailability: '/bookings/availability',
  confirmBooking: (id) => `/bookings/${id}/confirm`,
  startBooking: (id) => `/bookings/${id}/start`,
  completeBooking: (id) => `/bookings/${id}/complete`,
  cancelBooking: (id) => `/bookings/${id}/cancel`,
  noShowBooking: (id) => `/bookings/${id}/no-show`,
  
  // Members
  members: '/members',
  memberById: (id) => `/members/${id}`,
  memberStoredValue: (id) => `/members/${id}/stored-value`,
  memberLoyaltyPoints: (id) => `/members/${id}/loyalty-points`,
  memberTransactions: (id) => `/members/${id}/transactions`,
  memberTags: (id) => `/members/${id}/tags`,
  removeMemberTag: (memberId, tagId) => `/members/${memberId}/tags/${tagId}`,
  tags: '/members/tags',
  
  // Employees
  employees: '/employees',
  employeeById: (id) => `/employees/${id}`,
  employeeAvailability: (id) => `/employees/${id}/availability`,
  employeeRoles: '/employees/roles',
  employeeDepartments: '/employees/departments',
  
  // Schedule
  schedules: '/schedule',
  scheduleById: (id) => `/schedule/${id}`,
  bulkSchedules: '/schedule/bulk',
  weekSchedules: (weekStart) => `/schedule/week/${weekStart}`,
  
  // Reports
  dashboard: '/reports/dashboard',
  revenue: '/reports/revenue',
  services: '/reports/services',
  employees: '/reports/employees',
  members: '/reports/members',
  exportCsv: '/reports/export/csv',
};

// Generic API methods
export const apiService = {
  // GET request
  get: async (endpoint, params = {}) => {
    try {
      const response = await api.get(endpoint, { params });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || error.message);
    }
  },

  // POST request
  post: async (endpoint, data = {}) => {
    try {
      const response = await api.post(endpoint, data);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || error.message);
    }
  },

  // PUT request
  put: async (endpoint, data = {}) => {
    try {
      const response = await api.put(endpoint, data);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || error.message);
    }
  },

  // DELETE request
  delete: async (endpoint) => {
    try {
      const response = await api.delete(endpoint);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || error.message);
    }
  },
};

// Specific API services
export const bookingService = {
  // Get all bookings with optional filters
  getBookings: (filters = {}) => apiService.get(API_ENDPOINTS.bookings, filters),
  
  // Get booking by ID
  getBooking: (id) => apiService.get(API_ENDPOINTS.bookingById(id)),
  
  // Create new booking
  createBooking: (bookingData) => apiService.post(API_ENDPOINTS.bookings, bookingData),
  
  // Update booking
  updateBooking: (id, bookingData) => apiService.put(API_ENDPOINTS.bookingById(id), bookingData),
  
  // Confirm booking
  confirmBooking: (id) => apiService.post(API_ENDPOINTS.confirmBooking(id)),
  
  // Start booking
  startBooking: (id) => apiService.post(API_ENDPOINTS.startBooking(id)),
  
  // Complete booking
  completeBooking: (id) => apiService.post(API_ENDPOINTS.completeBooking(id)),
  
  // Cancel booking
  cancelBooking: (id, reason = '', fee = 0) => 
    apiService.post(API_ENDPOINTS.cancelBooking(id), { reason, cancellation_fee: fee }),
  
  // Mark as no-show
  markNoShow: (id) => apiService.post(API_ENDPOINTS.noShowBooking(id)),
  
  // Get availability
  getAvailability: (employeeId, date, serviceId = null) => 
    apiService.get(API_ENDPOINTS.bookingAvailability, { 
      employee_id: employeeId, 
      date, 
      service_id: serviceId 
    }),
};

export const memberService = {
  // Get all members with optional filters
  getMembers: (filters = {}) => apiService.get(API_ENDPOINTS.members, filters),
  
  // Get member by ID
  getMember: (id) => apiService.get(API_ENDPOINTS.memberById(id)),
  
  // Create new member
  createMember: (memberData) => apiService.post(API_ENDPOINTS.members, memberData),
  
  // Update member
  updateMember: (id, memberData) => apiService.put(API_ENDPOINTS.memberById(id), memberData),
  
  // Add stored value
  addStoredValue: (id, amount, description = '') => 
    apiService.post(API_ENDPOINTS.memberStoredValue(id), { amount, description }),
  
  // Add loyalty points
  addLoyaltyPoints: (id, points, description = '') => 
    apiService.post(API_ENDPOINTS.memberLoyaltyPoints(id), { points, description }),
  
  // Get member transactions
  getMemberTransactions: (id) => apiService.get(API_ENDPOINTS.memberTransactions(id)),
  
  // Add member tag
  addMemberTag: (id, tagName, assignedBy = 'System') => 
    apiService.post(API_ENDPOINTS.memberTags(id), { tag_name: tagName, assigned_by: assignedBy }),
  
  // Remove member tag
  removeMemberTag: (memberId, tagId) => 
    apiService.delete(API_ENDPOINTS.removeMemberTag(memberId, tagId)),
  
  // Get all tags
  getTags: () => apiService.get(API_ENDPOINTS.tags),
  
  // Create tag
  createTag: (tagData) => apiService.post(API_ENDPOINTS.tags, tagData),
};

export const employeeService = {
  // Get all employees with optional filters
  getEmployees: (filters = {}) => apiService.get(API_ENDPOINTS.employees, filters),
  
  // Get employee by ID
  getEmployee: (id) => apiService.get(API_ENDPOINTS.employeeById(id)),
  
  // Create new employee
  createEmployee: (employeeData) => apiService.post(API_ENDPOINTS.employees, employeeData),
  
  // Update employee
  updateEmployee: (id, employeeData) => apiService.put(API_ENDPOINTS.employeeById(id), employeeData),
  
  // Delete employee (soft delete)
  deleteEmployee: (id) => apiService.delete(API_ENDPOINTS.employeeById(id)),
  
  // Get employee availability
  getEmployeeAvailability: (id, dayOfWeek) => 
    apiService.get(API_ENDPOINTS.employeeAvailability(id), { day_of_week: dayOfWeek }),
  
  // Get employee roles
  getEmployeeRoles: () => apiService.get(API_ENDPOINTS.employeeRoles),
  
  // Get employee departments
  getEmployeeDepartments: () => apiService.get(API_ENDPOINTS.employeeDepartments),
};

export const scheduleService = {
  // Get all schedules with optional filters
  getSchedules: (filters = {}) => apiService.get(API_ENDPOINTS.schedules, filters),
  
  // Get schedule by ID
  getSchedule: (id) => apiService.get(API_ENDPOINTS.scheduleById(id)),
  
  // Create new schedule
  createSchedule: (scheduleData) => apiService.post(API_ENDPOINTS.schedules, scheduleData),
  
  // Update schedule
  updateSchedule: (id, scheduleData) => apiService.put(API_ENDPOINTS.scheduleById(id), scheduleData),
  
  // Delete schedule (soft delete)
  deleteSchedule: (id) => apiService.delete(API_ENDPOINTS.scheduleById(id)),
  
  // Create bulk schedules
  createBulkSchedules: (schedulesData) => 
    apiService.post(API_ENDPOINTS.bulkSchedules, { schedules: schedulesData }),
  
  // Get week schedules
  getWeekSchedules: (weekStartDate) => 
    apiService.get(API_ENDPOINTS.weekSchedules(weekStartDate)),
};

export const reportService = {
  // Get dashboard data
  getDashboardData: (startDate, endDate) => 
    apiService.get(API_ENDPOINTS.dashboard, { start_date: startDate, end_date: endDate }),
  
  // Get revenue report
  getRevenueReport: (startDate, endDate, groupBy = 'day', serviceId = null) => 
    apiService.get(API_ENDPOINTS.revenue, { 
      start_date: startDate, 
      end_date: endDate, 
      group_by: groupBy, 
      service_id: serviceId 
    }),
  
  // Get service report
  getServiceReport: (startDate, endDate) => 
    apiService.get(API_ENDPOINTS.services, { start_date: startDate, end_date: endDate }),
  
  // Get employee report
  getEmployeeReport: (startDate, endDate) => 
    apiService.get(API_ENDPOINTS.employees, { start_date: startDate, end_date: endDate }),
  
  // Get member report
  getMemberReport: (startDate, endDate) => 
    apiService.get(API_ENDPOINTS.members, { start_date: startDate, end_date: endDate }),
  
  // Export CSV
  exportCsv: (type, startDate, endDate) => 
    apiService.get(API_ENDPOINTS.exportCsv, { 
      type, 
      start_date: startDate, 
      end_date: endDate 
    }),
};

export default api;
