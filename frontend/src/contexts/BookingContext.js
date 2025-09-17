/**
 * Salon Booking System - Booking Context
 * Context provider for booking-related state and operations
 */

import React, { createContext, useContext, useReducer, useEffect } from 'react';
import { bookingService } from '../services/api';
import toast from 'react-hot-toast';

// Initial state
const initialState = {
  bookings: [],
  loading: false,
  error: null,
  selectedBooking: null,
  availability: [],
  filters: {
    status: '',
    member_id: '',
    employee_id: '',
    date: '',
    date_range: ''
  }
};

// Action types
const BOOKING_ACTIONS = {
  SET_LOADING: 'SET_LOADING',
  SET_ERROR: 'SET_ERROR',
  SET_BOOKINGS: 'SET_BOOKINGS',
  ADD_BOOKING: 'ADD_BOOKING',
  UPDATE_BOOKING: 'UPDATE_BOOKING',
  REMOVE_BOOKING: 'REMOVE_BOOKING',
  SET_SELECTED_BOOKING: 'SET_SELECTED_BOOKING',
  SET_AVAILABILITY: 'SET_AVAILABILITY',
  SET_FILTERS: 'SET_FILTERS',
  CLEAR_ERROR: 'CLEAR_ERROR'
};

// Reducer function
const bookingReducer = (state, action) => {
  switch (action.type) {
    case BOOKING_ACTIONS.SET_LOADING:
      return { ...state, loading: action.payload };
    
    case BOOKING_ACTIONS.SET_ERROR:
      return { ...state, error: action.payload, loading: false };
    
    case BOOKING_ACTIONS.CLEAR_ERROR:
      return { ...state, error: null };
    
    case BOOKING_ACTIONS.SET_BOOKINGS:
      return { ...state, bookings: action.payload, loading: false };
    
    case BOOKING_ACTIONS.ADD_BOOKING:
      return { ...state, bookings: [...state.bookings, action.payload] };
    
    case BOOKING_ACTIONS.UPDATE_BOOKING:
      return {
        ...state,
        bookings: state.bookings.map(booking =>
          booking.id === action.payload.id ? action.payload : booking
        )
      };
    
    case BOOKING_ACTIONS.REMOVE_BOOKING:
      return {
        ...state,
        bookings: state.bookings.filter(booking => booking.id !== action.payload)
      };
    
    case BOOKING_ACTIONS.SET_SELECTED_BOOKING:
      return { ...state, selectedBooking: action.payload };
    
    case BOOKING_ACTIONS.SET_AVAILABILITY:
      return { ...state, availability: action.payload };
    
    case BOOKING_ACTIONS.SET_FILTERS:
      return { ...state, filters: { ...state.filters, ...action.payload } };
    
    default:
      return state;
  }
};

// Create context
const BookingContext = createContext();

// Custom hook to use booking context
export const useBooking = () => {
  const context = useContext(BookingContext);
  if (!context) {
    throw new Error('useBooking must be used within a BookingProvider');
  }
  return context;
};

// Provider component
export const BookingProvider = ({ children }) => {
  const [state, dispatch] = useReducer(bookingReducer, initialState);

  // Load bookings on mount
  useEffect(() => {
    loadBookings();
  }, []);

  // Load bookings with current filters
  const loadBookings = async () => {
    try {
      dispatch({ type: BOOKING_ACTIONS.SET_LOADING, payload: true });
      const response = await bookingService.getBookings(state.filters);
      
      if (response.success) {
        dispatch({ type: BOOKING_ACTIONS.SET_BOOKINGS, payload: response.data });
      } else {
        dispatch({ type: BOOKING_ACTIONS.SET_ERROR, payload: response.error });
      }
    } catch (error) {
      dispatch({ type: BOOKING_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to load bookings');
    }
  };

  // Create new booking
  const createBooking = async (bookingData) => {
    try {
      dispatch({ type: BOOKING_ACTIONS.SET_LOADING, payload: true });
      const response = await bookingService.createBooking(bookingData);
      
      if (response.success) {
        dispatch({ type: BOOKING_ACTIONS.ADD_BOOKING, payload: response.data });
        toast.success('Booking created successfully');
        return response.data;
      } else {
        dispatch({ type: BOOKING_ACTIONS.SET_ERROR, payload: response.error });
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      dispatch({ type: BOOKING_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to create booking');
      return null;
    }
  };

  // Update booking
  const updateBooking = async (id, bookingData) => {
    try {
      dispatch({ type: BOOKING_ACTIONS.SET_LOADING, payload: true });
      const response = await bookingService.updateBooking(id, bookingData);
      
      if (response.success) {
        dispatch({ type: BOOKING_ACTIONS.UPDATE_BOOKING, payload: response.data });
        toast.success('Booking updated successfully');
        return response.data;
      } else {
        dispatch({ type: BOOKING_ACTIONS.SET_ERROR, payload: response.error });
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      dispatch({ type: BOOKING_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to update booking');
      return null;
    }
  };

  // Confirm booking
  const confirmBooking = async (id) => {
    try {
      const response = await bookingService.confirmBooking(id);
      
      if (response.success) {
        dispatch({ type: BOOKING_ACTIONS.UPDATE_BOOKING, payload: response.data });
        toast.success('Booking confirmed');
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to confirm booking');
      return null;
    }
  };

  // Start booking
  const startBooking = async (id) => {
    try {
      const response = await bookingService.startBooking(id);
      
      if (response.success) {
        dispatch({ type: BOOKING_ACTIONS.UPDATE_BOOKING, payload: response.data });
        toast.success('Service started');
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to start booking');
      return null;
    }
  };

  // Complete booking
  const completeBooking = async (id) => {
    try {
      const response = await bookingService.completeBooking(id);
      
      if (response.success) {
        dispatch({ type: BOOKING_ACTIONS.UPDATE_BOOKING, payload: response.data });
        toast.success('Service completed');
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to complete booking');
      return null;
    }
  };

  // Cancel booking
  const cancelBooking = async (id, reason = '', fee = 0) => {
    try {
      const response = await bookingService.cancelBooking(id, reason, fee);
      
      if (response.success) {
        dispatch({ type: BOOKING_ACTIONS.UPDATE_BOOKING, payload: response.data });
        toast.success('Booking cancelled');
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to cancel booking');
      return null;
    }
  };

  // Mark as no-show
  const markNoShow = async (id) => {
    try {
      const response = await bookingService.markNoShow(id);
      
      if (response.success) {
        dispatch({ type: BOOKING_ACTIONS.UPDATE_BOOKING, payload: response.data });
        toast.success('Marked as no-show');
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to mark as no-show');
      return null;
    }
  };

  // Get availability
  const getAvailability = async (employeeId, date, serviceId = null) => {
    try {
      const response = await bookingService.getAvailability(employeeId, date, serviceId);
      
      if (response.success) {
        dispatch({ type: BOOKING_ACTIONS.SET_AVAILABILITY, payload: response.data });
        return response.data;
      } else {
        toast.error(response.error);
        return [];
      }
    } catch (error) {
      toast.error('Failed to get availability');
      return [];
    }
  };

  // Set filters
  const setFilters = (filters) => {
    dispatch({ type: BOOKING_ACTIONS.SET_FILTERS, payload: filters });
  };

  // Set selected booking
  const setSelectedBooking = (booking) => {
    dispatch({ type: BOOKING_ACTIONS.SET_SELECTED_BOOKING, payload: booking });
  };

  // Clear error
  const clearError = () => {
    dispatch({ type: BOOKING_ACTIONS.CLEAR_ERROR });
  };

  // Get booking by ID
  const getBooking = async (id) => {
    try {
      const response = await bookingService.getBooking(id);
      
      if (response.success) {
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to get booking');
      return null;
    }
  };

  const value = {
    // State
    ...state,
    
    // Actions
    loadBookings,
    createBooking,
    updateBooking,
    confirmBooking,
    startBooking,
    completeBooking,
    cancelBooking,
    markNoShow,
    getAvailability,
    setFilters,
    setSelectedBooking,
    clearError,
    getBooking
  };

  return (
    <BookingContext.Provider value={value}>
      {children}
    </BookingContext.Provider>
  );
};
