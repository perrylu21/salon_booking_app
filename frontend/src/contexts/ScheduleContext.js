/**
 * Salon Booking System - Schedule Context
 * Context provider for schedule-related state and operations
 */

import React, { createContext, useContext, useReducer, useEffect } from 'react';
import { scheduleService } from '../services/api';
import toast from 'react-hot-toast';

// Initial state
const initialState = {
  schedules: [],
  weekSchedules: {},
  loading: false,
  error: null,
  selectedSchedule: null,
  currentWeek: new Date().toISOString().split('T')[0], // YYYY-MM-DD format
  filters: {
    employee_id: '',
    day_of_week: '',
    week_start_date: '',
    is_active: ''
  }
};

// Action types
const SCHEDULE_ACTIONS = {
  SET_LOADING: 'SET_LOADING',
  SET_ERROR: 'SET_ERROR',
  SET_SCHEDULES: 'SET_SCHEDULES',
  ADD_SCHEDULE: 'ADD_SCHEDULE',
  UPDATE_SCHEDULE: 'UPDATE_SCHEDULE',
  REMOVE_SCHEDULE: 'REMOVE_SCHEDULE',
  SET_SELECTED_SCHEDULE: 'SET_SELECTED_SCHEDULE',
  SET_WEEK_SCHEDULES: 'SET_WEEK_SCHEDULES',
  SET_CURRENT_WEEK: 'SET_CURRENT_WEEK',
  SET_FILTERS: 'SET_FILTERS',
  CLEAR_ERROR: 'CLEAR_ERROR'
};

// Reducer function
const scheduleReducer = (state, action) => {
  switch (action.type) {
    case SCHEDULE_ACTIONS.SET_LOADING:
      return { ...state, loading: action.payload };
    
    case SCHEDULE_ACTIONS.SET_ERROR:
      return { ...state, error: action.payload, loading: false };
    
    case SCHEDULE_ACTIONS.CLEAR_ERROR:
      return { ...state, error: null };
    
    case SCHEDULE_ACTIONS.SET_SCHEDULES:
      return { ...state, schedules: action.payload, loading: false };
    
    case SCHEDULE_ACTIONS.ADD_SCHEDULE:
      return { ...state, schedules: [...state.schedules, action.payload] };
    
    case SCHEDULE_ACTIONS.UPDATE_SCHEDULE:
      return {
        ...state,
        schedules: state.schedules.map(schedule =>
          schedule.id === action.payload.id ? action.payload : schedule
        )
      };
    
    case SCHEDULE_ACTIONS.REMOVE_SCHEDULE:
      return {
        ...state,
        schedules: state.schedules.filter(schedule => schedule.id !== action.payload)
      };
    
    case SCHEDULE_ACTIONS.SET_SELECTED_SCHEDULE:
      return { ...state, selectedSchedule: action.payload };
    
    case SCHEDULE_ACTIONS.SET_WEEK_SCHEDULES:
      return { ...state, weekSchedules: action.payload };
    
    case SCHEDULE_ACTIONS.SET_CURRENT_WEEK:
      return { ...state, currentWeek: action.payload };
    
    case SCHEDULE_ACTIONS.SET_FILTERS:
      return { ...state, filters: { ...state.filters, ...action.payload } };
    
    default:
      return state;
  }
};

// Create context
const ScheduleContext = createContext();

// Custom hook to use schedule context
export const useSchedule = () => {
  const context = useContext(ScheduleContext);
  if (!context) {
    throw new Error('useSchedule must be used within a ScheduleProvider');
  }
  return context;
};

// Helper function to get week start date
const getWeekStartDate = (date) => {
  const d = new Date(date);
  const day = d.getDay();
  const diff = d.getDate() - day + (day === 0 ? -6 : 1); // Adjust when day is Sunday
  const weekStart = new Date(d.setDate(diff));
  return weekStart.toISOString().split('T')[0];
};

// Provider component
export const ScheduleProvider = ({ children }) => {
  const [state, dispatch] = useReducer(scheduleReducer, initialState);

  // Load schedules on mount
  useEffect(() => {
    loadSchedules();
    loadWeekSchedules(state.currentWeek);
  }, []);

  // Load schedules with current filters
  const loadSchedules = async () => {
    try {
      dispatch({ type: SCHEDULE_ACTIONS.SET_LOADING, payload: true });
      const response = await scheduleService.getSchedules(state.filters);
      
      if (response.success) {
        dispatch({ type: SCHEDULE_ACTIONS.SET_SCHEDULES, payload: response.data });
      } else {
        dispatch({ type: SCHEDULE_ACTIONS.SET_ERROR, payload: response.error });
      }
    } catch (error) {
      dispatch({ type: SCHEDULE_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to load schedules');
    }
  };

  // Load week schedules
  const loadWeekSchedules = async (weekStartDate) => {
    try {
      const response = await scheduleService.getWeekSchedules(weekStartDate);
      
      if (response.success) {
        dispatch({ type: SCHEDULE_ACTIONS.SET_WEEK_SCHEDULES, payload: response.data });
      } else {
        toast.error(response.error);
      }
    } catch (error) {
      toast.error('Failed to load week schedules');
    }
  };

  // Create new schedule
  const createSchedule = async (scheduleData) => {
    try {
      dispatch({ type: SCHEDULE_ACTIONS.SET_LOADING, payload: true });
      const response = await scheduleService.createSchedule(scheduleData);
      
      if (response.success) {
        dispatch({ type: SCHEDULE_ACTIONS.ADD_SCHEDULE, payload: response.data });
        toast.success('Schedule created successfully');
        return response.data;
      } else {
        dispatch({ type: SCHEDULE_ACTIONS.SET_ERROR, payload: response.error });
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      dispatch({ type: SCHEDULE_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to create schedule');
      return null;
    }
  };

  // Update schedule
  const updateSchedule = async (id, scheduleData) => {
    try {
      dispatch({ type: SCHEDULE_ACTIONS.SET_LOADING, payload: true });
      const response = await scheduleService.updateSchedule(id, scheduleData);
      
      if (response.success) {
        dispatch({ type: SCHEDULE_ACTIONS.UPDATE_SCHEDULE, payload: response.data });
        toast.success('Schedule updated successfully');
        return response.data;
      } else {
        dispatch({ type: SCHEDULE_ACTIONS.SET_ERROR, payload: response.error });
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      dispatch({ type: SCHEDULE_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to update schedule');
      return null;
    }
  };

  // Delete schedule (soft delete)
  const deleteSchedule = async (id) => {
    try {
      const response = await scheduleService.deleteSchedule(id);
      
      if (response.success) {
        dispatch({ type: SCHEDULE_ACTIONS.REMOVE_SCHEDULE, payload: id });
        toast.success('Schedule deactivated successfully');
        return true;
      } else {
        toast.error(response.error);
        return false;
      }
    } catch (error) {
      toast.error('Failed to delete schedule');
      return false;
    }
  };

  // Create bulk schedules
  const createBulkSchedules = async (schedulesData) => {
    try {
      dispatch({ type: SCHEDULE_ACTIONS.SET_LOADING, payload: true });
      const response = await scheduleService.createBulkSchedules(schedulesData);
      
      if (response.success) {
        // Reload schedules to get updated data
        loadSchedules();
        toast.success(`Created ${response.count} schedules successfully`);
        return response.data;
      } else {
        dispatch({ type: SCHEDULE_ACTIONS.SET_ERROR, payload: response.error });
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      dispatch({ type: SCHEDULE_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to create bulk schedules');
      return null;
    }
  };

  // Set current week
  const setCurrentWeek = (weekStartDate) => {
    dispatch({ type: SCHEDULE_ACTIONS.SET_CURRENT_WEEK, payload: weekStartDate });
    loadWeekSchedules(weekStartDate);
  };

  // Navigate to previous week
  const goToPreviousWeek = () => {
    const currentDate = new Date(state.currentWeek);
    const previousWeek = new Date(currentDate);
    previousWeek.setDate(currentDate.getDate() - 7);
    const weekStart = getWeekStartDate(previousWeek);
    setCurrentWeek(weekStart);
  };

  // Navigate to next week
  const goToNextWeek = () => {
    const currentDate = new Date(state.currentWeek);
    const nextWeek = new Date(currentDate);
    nextWeek.setDate(currentDate.getDate() + 7);
    const weekStart = getWeekStartDate(nextWeek);
    setCurrentWeek(weekStart);
  };

  // Go to current week
  const goToCurrentWeek = () => {
    const weekStart = getWeekStartDate(new Date());
    setCurrentWeek(weekStart);
  };

  // Set filters
  const setFilters = (filters) => {
    dispatch({ type: SCHEDULE_ACTIONS.SET_FILTERS, payload: filters });
  };

  // Set selected schedule
  const setSelectedSchedule = (schedule) => {
    dispatch({ type: SCHEDULE_ACTIONS.SET_SELECTED_SCHEDULE, payload: schedule });
  };

  // Clear error
  const clearError = () => {
    dispatch({ type: SCHEDULE_ACTIONS.CLEAR_ERROR });
  };

  // Get schedule by ID
  const getSchedule = async (id) => {
    try {
      const response = await scheduleService.getSchedule(id);
      
      if (response.success) {
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to get schedule');
      return null;
    }
  };

  const value = {
    // State
    ...state,
    
    // Actions
    loadSchedules,
    loadWeekSchedules,
    createSchedule,
    updateSchedule,
    deleteSchedule,
    createBulkSchedules,
    setCurrentWeek,
    goToPreviousWeek,
    goToNextWeek,
    goToCurrentWeek,
    setFilters,
    setSelectedSchedule,
    clearError,
    getSchedule
  };

  return (
    <ScheduleContext.Provider value={value}>
      {children}
    </ScheduleContext.Provider>
  );
};
