/**
 * Salon Booking System - Main App Component
 * This is the main application component that handles routing and layout.
 */

import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { DndProvider } from 'react-dnd';
import { HTML5Backend } from 'react-dnd-html5-backend';

// Import components
import Layout from './components/Layout/Layout';
import Dashboard from './pages/Dashboard/Dashboard';
import BookingPage from './pages/Booking/BookingPage';
import SchedulePage from './pages/Schedule/SchedulePage';
import MembersPage from './pages/Members/MembersPage';
import MarketingPage from './pages/Marketing/MarketingPage';
import ReportsPage from './pages/Reports/ReportsPage';
import WalletPage from './pages/Wallet/WalletPage';

// Import context providers
import { BookingProvider } from './contexts/BookingContext';
import { MemberProvider } from './contexts/MemberContext';
import { EmployeeProvider } from './contexts/EmployeeContext';
import { ScheduleProvider } from './contexts/ScheduleContext';

/**
 * Main App Component
 * Provides context providers and routing for the entire application
 */
function App() {
  return (
    <DndProvider backend={HTML5Backend}>
      <BookingProvider>
        <MemberProvider>
          <EmployeeProvider>
            <ScheduleProvider>
              <Layout>
                <Routes>
                  <Route path="/" element={<Dashboard />} />
                  <Route path="/booking" element={<BookingPage />} />
                  <Route path="/schedule" element={<SchedulePage />} />
                  <Route path="/members" element={<MembersPage />} />
                  <Route path="/marketing" element={<MarketingPage />} />
                  <Route path="/reports" element={<ReportsPage />} />
                  <Route path="/wallet" element={<WalletPage />} />
                </Routes>
              </Layout>
            </ScheduleProvider>
          </EmployeeProvider>
        </MemberProvider>
      </BookingProvider>
    </DndProvider>
  );
}

export default App;
