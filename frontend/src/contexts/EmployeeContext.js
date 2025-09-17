/**
 * Salon Booking System - Employee Context
 * Context provider for employee-related state and operations
 */

import React, { createContext, useContext, useReducer, useEffect } from 'react';
import { employeeService } from '../services/api';
import toast from 'react-hot-toast';

// Initial state
const initialState = {
  employees: [],
  roles: [],
  departments: [],
  loading: false,
  error: null,
  selectedEmployee: null,
  filters: {
    search: '',
    role: '',
    department: '',
    is_active: '',
    is_available: ''
  }
};

// Action types
const EMPLOYEE_ACTIONS = {
  SET_LOADING: 'SET_LOADING',
  SET_ERROR: 'SET_ERROR',
  SET_EMPLOYEES: 'SET_EMPLOYEES',
  ADD_EMPLOYEE: 'ADD_EMPLOYEE',
  UPDATE_EMPLOYEE: 'UPDATE_EMPLOYEE',
  REMOVE_EMPLOYEE: 'REMOVE_EMPLOYEE',
  SET_SELECTED_EMPLOYEE: 'SET_SELECTED_EMPLOYEE',
  SET_ROLES: 'SET_ROLES',
  SET_DEPARTMENTS: 'SET_DEPARTMENTS',
  SET_FILTERS: 'SET_FILTERS',
  CLEAR_ERROR: 'CLEAR_ERROR'
};

// Reducer function
const employeeReducer = (state, action) => {
  switch (action.type) {
    case EMPLOYEE_ACTIONS.SET_LOADING:
      return { ...state, loading: action.payload };
    
    case EMPLOYEE_ACTIONS.SET_ERROR:
      return { ...state, error: action.payload, loading: false };
    
    case EMPLOYEE_ACTIONS.CLEAR_ERROR:
      return { ...state, error: null };
    
    case EMPLOYEE_ACTIONS.SET_EMPLOYEES:
      return { ...state, employees: action.payload, loading: false };
    
    case EMPLOYEE_ACTIONS.ADD_EMPLOYEE:
      return { ...state, employees: [...state.employees, action.payload] };
    
    case EMPLOYEE_ACTIONS.UPDATE_EMPLOYEE:
      return {
        ...state,
        employees: state.employees.map(employee =>
          employee.id === action.payload.id ? action.payload : employee
        )
      };
    
    case EMPLOYEE_ACTIONS.REMOVE_EMPLOYEE:
      return {
        ...state,
        employees: state.employees.filter(employee => employee.id !== action.payload)
      };
    
    case EMPLOYEE_ACTIONS.SET_SELECTED_EMPLOYEE:
      return { ...state, selectedEmployee: action.payload };
    
    case EMPLOYEE_ACTIONS.SET_ROLES:
      return { ...state, roles: action.payload };
    
    case EMPLOYEE_ACTIONS.SET_DEPARTMENTS:
      return { ...state, departments: action.payload };
    
    case EMPLOYEE_ACTIONS.SET_FILTERS:
      return { ...state, filters: { ...state.filters, ...action.payload } };
    
    default:
      return state;
  }
};

// Create context
const EmployeeContext = createContext();

// Custom hook to use employee context
export const useEmployee = () => {
  const context = useContext(EmployeeContext);
  if (!context) {
    throw new Error('useEmployee must be used within an EmployeeProvider');
  }
  return context;
};

// Provider component
export const EmployeeProvider = ({ children }) => {
  const [state, dispatch] = useReducer(employeeReducer, initialState);

  // Load employees, roles, and departments on mount
  useEffect(() => {
    loadEmployees();
    loadRoles();
    loadDepartments();
  }, []);

  // Load employees with current filters
  const loadEmployees = async () => {
    try {
      dispatch({ type: EMPLOYEE_ACTIONS.SET_LOADING, payload: true });
      const response = await employeeService.getEmployees(state.filters);
      
      if (response.success) {
        dispatch({ type: EMPLOYEE_ACTIONS.SET_EMPLOYEES, payload: response.data });
      } else {
        dispatch({ type: EMPLOYEE_ACTIONS.SET_ERROR, payload: response.error });
      }
    } catch (error) {
      dispatch({ type: EMPLOYEE_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to load employees');
    }
  };

  // Load roles
  const loadRoles = async () => {
    try {
      const response = await employeeService.getEmployeeRoles();
      
      if (response.success) {
        dispatch({ type: EMPLOYEE_ACTIONS.SET_ROLES, payload: response.data });
      }
    } catch (error) {
      console.error('Failed to load roles:', error);
    }
  };

  // Load departments
  const loadDepartments = async () => {
    try {
      const response = await employeeService.getEmployeeDepartments();
      
      if (response.success) {
        dispatch({ type: EMPLOYEE_ACTIONS.SET_DEPARTMENTS, payload: response.data });
      }
    } catch (error) {
      console.error('Failed to load departments:', error);
    }
  };

  // Create new employee
  const createEmployee = async (employeeData) => {
    try {
      dispatch({ type: EMPLOYEE_ACTIONS.SET_LOADING, payload: true });
      const response = await employeeService.createEmployee(employeeData);
      
      if (response.success) {
        dispatch({ type: EMPLOYEE_ACTIONS.ADD_EMPLOYEE, payload: response.data });
        toast.success('Employee created successfully');
        return response.data;
      } else {
        dispatch({ type: EMPLOYEE_ACTIONS.SET_ERROR, payload: response.error });
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      dispatch({ type: EMPLOYEE_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to create employee');
      return null;
    }
  };

  // Update employee
  const updateEmployee = async (id, employeeData) => {
    try {
      dispatch({ type: EMPLOYEE_ACTIONS.SET_LOADING, payload: true });
      const response = await employeeService.updateEmployee(id, employeeData);
      
      if (response.success) {
        dispatch({ type: EMPLOYEE_ACTIONS.UPDATE_EMPLOYEE, payload: response.data });
        toast.success('Employee updated successfully');
        return response.data;
      } else {
        dispatch({ type: EMPLOYEE_ACTIONS.SET_ERROR, payload: response.error });
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      dispatch({ type: EMPLOYEE_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to update employee');
      return null;
    }
  };

  // Delete employee (soft delete)
  const deleteEmployee = async (id) => {
    try {
      const response = await employeeService.deleteEmployee(id);
      
      if (response.success) {
        dispatch({ type: EMPLOYEE_ACTIONS.REMOVE_EMPLOYEE, payload: id });
        toast.success('Employee deactivated successfully');
        return true;
      } else {
        toast.error(response.error);
        return false;
      }
    } catch (error) {
      toast.error('Failed to delete employee');
      return false;
    }
  };

  // Get employee availability
  const getEmployeeAvailability = async (id, dayOfWeek) => {
    try {
      const response = await employeeService.getEmployeeAvailability(id, dayOfWeek);
      
      if (response.success) {
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to get employee availability');
      return null;
    }
  };

  // Set filters
  const setFilters = (filters) => {
    dispatch({ type: EMPLOYEE_ACTIONS.SET_FILTERS, payload: filters });
  };

  // Set selected employee
  const setSelectedEmployee = (employee) => {
    dispatch({ type: EMPLOYEE_ACTIONS.SET_SELECTED_EMPLOYEE, payload: employee });
  };

  // Clear error
  const clearError = () => {
    dispatch({ type: EMPLOYEE_ACTIONS.CLEAR_ERROR });
  };

  // Get employee by ID
  const getEmployee = async (id) => {
    try {
      const response = await employeeService.getEmployee(id);
      
      if (response.success) {
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to get employee');
      return null;
    }
  };

  const value = {
    // State
    ...state,
    
    // Actions
    loadEmployees,
    createEmployee,
    updateEmployee,
    deleteEmployee,
    getEmployeeAvailability,
    setFilters,
    setSelectedEmployee,
    clearError,
    getEmployee
  };

  return (
    <EmployeeContext.Provider value={value}>
      {children}
    </EmployeeContext.Provider>
  );
};
