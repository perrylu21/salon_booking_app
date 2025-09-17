/**
 * Salon Booking System - Layout Component
 * Main layout component with navigation and header
 */

import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import './Layout.css';

const Layout = ({ children }) => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const location = useLocation();

  const navigation = [
    { name: 'Dashboard', href: '/', icon: '📊' },
    { name: 'Booking', href: '/booking', icon: '📅' },
    { name: 'Schedule', href: '/schedule', icon: '👥' },
    { name: 'Members', href: '/members', icon: '👤' },
    { name: 'Marketing', href: '/marketing', icon: '📢' },
    { name: 'Reports', href: '/reports', icon: '📈' },
    { name: 'Wallet', href: '/wallet', icon: '💳' },
  ];

  const isActive = (href) => {
    return location.pathname === href;
  };

  return (
    <div className="layout">
      {/* Mobile sidebar overlay */}
      {sidebarOpen && (
        <div 
          className="sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside className={`sidebar ${sidebarOpen ? 'sidebar-open' : ''}`}>
        <div className="sidebar-header">
          <h1 className="sidebar-title">Salon Booking</h1>
          <button 
            className="sidebar-close"
            onClick={() => setSidebarOpen(false)}
          >
            ✕
          </button>
        </div>
        
        <nav className="sidebar-nav">
          {navigation.map((item) => (
            <Link
              key={item.name}
              to={item.href}
              className={`nav-item ${isActive(item.href) ? 'nav-item-active' : ''}`}
              onClick={() => setSidebarOpen(false)}
            >
              <span className="nav-icon">{item.icon}</span>
              <span className="nav-text">{item.name}</span>
            </Link>
          ))}
        </nav>
      </aside>

      {/* Main content */}
      <div className="main-content">
        {/* Header */}
        <header className="header">
          <div className="header-left">
            <button 
              className="menu-button"
              onClick={() => setSidebarOpen(true)}
            >
              ☰
            </button>
            <h2 className="page-title">
              {navigation.find(item => item.href === location.pathname)?.name || 'Dashboard'}
            </h2>
          </div>
          
          <div className="header-right">
            <div className="user-info">
              <span className="user-name">Admin User</span>
              <div className="user-avatar">👤</div>
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="page-content">
          {children}
        </main>
      </div>
    </div>
  );
};

export default Layout;
