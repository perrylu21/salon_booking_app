/**
 * Salon Booking System - Member Context
 * Context provider for member-related state and operations
 */

import React, { createContext, useContext, useReducer, useEffect } from 'react';
import { memberService } from '../services/api';
import toast from 'react-hot-toast';

// Initial state
const initialState = {
  members: [],
  tags: [],
  loading: false,
  error: null,
  selectedMember: null,
  filters: {
    search: '',
    membership_level: '',
    tag: '',
    is_active: ''
  }
};

// Action types
const MEMBER_ACTIONS = {
  SET_LOADING: 'SET_LOADING',
  SET_ERROR: 'SET_ERROR',
  SET_MEMBERS: 'SET_MEMBERS',
  ADD_MEMBER: 'ADD_MEMBER',
  UPDATE_MEMBER: 'UPDATE_MEMBER',
  REMOVE_MEMBER: 'REMOVE_MEMBER',
  SET_SELECTED_MEMBER: 'SET_SELECTED_MEMBER',
  SET_TAGS: 'SET_TAGS',
  ADD_TAG: 'ADD_TAG',
  SET_FILTERS: 'SET_FILTERS',
  CLEAR_ERROR: 'CLEAR_ERROR'
};

// Reducer function
const memberReducer = (state, action) => {
  switch (action.type) {
    case MEMBER_ACTIONS.SET_LOADING:
      return { ...state, loading: action.payload };
    
    case MEMBER_ACTIONS.SET_ERROR:
      return { ...state, error: action.payload, loading: false };
    
    case MEMBER_ACTIONS.CLEAR_ERROR:
      return { ...state, error: null };
    
    case MEMBER_ACTIONS.SET_MEMBERS:
      return { ...state, members: action.payload, loading: false };
    
    case MEMBER_ACTIONS.ADD_MEMBER:
      return { ...state, members: [...state.members, action.payload] };
    
    case MEMBER_ACTIONS.UPDATE_MEMBER:
      return {
        ...state,
        members: state.members.map(member =>
          member.id === action.payload.id ? action.payload : member
        )
      };
    
    case MEMBER_ACTIONS.REMOVE_MEMBER:
      return {
        ...state,
        members: state.members.filter(member => member.id !== action.payload)
      };
    
    case MEMBER_ACTIONS.SET_SELECTED_MEMBER:
      return { ...state, selectedMember: action.payload };
    
    case MEMBER_ACTIONS.SET_TAGS:
      return { ...state, tags: action.payload };
    
    case MEMBER_ACTIONS.ADD_TAG:
      return { ...state, tags: [...state.tags, action.payload] };
    
    case MEMBER_ACTIONS.SET_FILTERS:
      return { ...state, filters: { ...state.filters, ...action.payload } };
    
    default:
      return state;
  }
};

// Create context
const MemberContext = createContext();

// Custom hook to use member context
export const useMember = () => {
  const context = useContext(MemberContext);
  if (!context) {
    throw new Error('useMember must be used within a MemberProvider');
  }
  return context;
};

// Provider component
export const MemberProvider = ({ children }) => {
  const [state, dispatch] = useReducer(memberReducer, initialState);

  // Load members and tags on mount
  useEffect(() => {
    loadMembers();
    loadTags();
  }, []);

  // Load members with current filters
  const loadMembers = async () => {
    try {
      dispatch({ type: MEMBER_ACTIONS.SET_LOADING, payload: true });
      const response = await memberService.getMembers(state.filters);
      
      if (response.success) {
        dispatch({ type: MEMBER_ACTIONS.SET_MEMBERS, payload: response.data });
      } else {
        dispatch({ type: MEMBER_ACTIONS.SET_ERROR, payload: response.error });
      }
    } catch (error) {
      dispatch({ type: MEMBER_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to load members');
    }
  };

  // Load tags
  const loadTags = async () => {
    try {
      const response = await memberService.getTags();
      
      if (response.success) {
        dispatch({ type: MEMBER_ACTIONS.SET_TAGS, payload: response.data });
      }
    } catch (error) {
      console.error('Failed to load tags:', error);
    }
  };

  // Create new member
  const createMember = async (memberData) => {
    try {
      dispatch({ type: MEMBER_ACTIONS.SET_LOADING, payload: true });
      const response = await memberService.createMember(memberData);
      
      if (response.success) {
        dispatch({ type: MEMBER_ACTIONS.ADD_MEMBER, payload: response.data });
        toast.success('Member created successfully');
        return response.data;
      } else {
        dispatch({ type: MEMBER_ACTIONS.SET_ERROR, payload: response.error });
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      dispatch({ type: MEMBER_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to create member');
      return null;
    }
  };

  // Update member
  const updateMember = async (id, memberData) => {
    try {
      dispatch({ type: MEMBER_ACTIONS.SET_LOADING, payload: true });
      const response = await memberService.updateMember(id, memberData);
      
      if (response.success) {
        dispatch({ type: MEMBER_ACTIONS.UPDATE_MEMBER, payload: response.data });
        toast.success('Member updated successfully');
        return response.data;
      } else {
        dispatch({ type: MEMBER_ACTIONS.SET_ERROR, payload: response.error });
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      dispatch({ type: MEMBER_ACTIONS.SET_ERROR, payload: error.message });
      toast.error('Failed to update member');
      return null;
    }
  };

  // Add stored value
  const addStoredValue = async (id, amount, description = '') => {
    try {
      const response = await memberService.addStoredValue(id, amount, description);
      
      if (response.success) {
        dispatch({ type: MEMBER_ACTIONS.UPDATE_MEMBER, payload: response.data });
        toast.success(`Added $${amount} to stored value`);
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to add stored value');
      return null;
    }
  };

  // Add loyalty points
  const addLoyaltyPoints = async (id, points, description = '') => {
    try {
      const response = await memberService.addLoyaltyPoints(id, points, description);
      
      if (response.success) {
        dispatch({ type: MEMBER_ACTIONS.UPDATE_MEMBER, payload: response.data });
        toast.success(`Added ${points} loyalty points`);
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to add loyalty points');
      return null;
    }
  };

  // Add member tag
  const addMemberTag = async (memberId, tagName, assignedBy = 'System') => {
    try {
      const response = await memberService.addMemberTag(memberId, tagName, assignedBy);
      
      if (response.success) {
        // Reload members to get updated tag information
        loadMembers();
        toast.success(`Tag "${tagName}" added to member`);
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to add member tag');
      return null;
    }
  };

  // Remove member tag
  const removeMemberTag = async (memberId, tagId) => {
    try {
      const response = await memberService.removeMemberTag(memberId, tagId);
      
      if (response.success) {
        // Reload members to get updated tag information
        loadMembers();
        toast.success('Tag removed from member');
        return true;
      } else {
        toast.error(response.error);
        return false;
      }
    } catch (error) {
      toast.error('Failed to remove member tag');
      return false;
    }
  };

  // Create tag
  const createTag = async (tagData) => {
    try {
      const response = await memberService.createTag(tagData);
      
      if (response.success) {
        dispatch({ type: MEMBER_ACTIONS.ADD_TAG, payload: response.data });
        toast.success('Tag created successfully');
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to create tag');
      return null;
    }
  };

  // Set filters
  const setFilters = (filters) => {
    dispatch({ type: MEMBER_ACTIONS.SET_FILTERS, payload: filters });
  };

  // Set selected member
  const setSelectedMember = (member) => {
    dispatch({ type: MEMBER_ACTIONS.SET_SELECTED_MEMBER, payload: member });
  };

  // Clear error
  const clearError = () => {
    dispatch({ type: MEMBER_ACTIONS.CLEAR_ERROR });
  };

  // Get member by ID
  const getMember = async (id) => {
    try {
      const response = await memberService.getMember(id);
      
      if (response.success) {
        return response.data;
      } else {
        toast.error(response.error);
        return null;
      }
    } catch (error) {
      toast.error('Failed to get member');
      return null;
    }
  };

  const value = {
    // State
    ...state,
    
    // Actions
    loadMembers,
    createMember,
    updateMember,
    addStoredValue,
    addLoyaltyPoints,
    addMemberTag,
    removeMemberTag,
    createTag,
    setFilters,
    setSelectedMember,
    clearError,
    getMember
  };

  return (
    <MemberContext.Provider value={value}>
      {children}
    </MemberContext.Provider>
  );
};
