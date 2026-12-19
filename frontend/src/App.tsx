import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import {
  BarChart3,
  Building2,
  CheckCircle2,
  ClipboardCheck,
  ClipboardList,
  Layers,
  LayoutDashboard,
  MapPin,
  Package,
  PackagePlus,
  ShieldCheck,
  Truck,
  UserCircle,
  Users,
} from 'lucide-react';
import { AuthProvider } from './context/AuthContext';
import { ProtectedRoute } from './components/ProtectedRoute';
import { PublicLayout } from './layouts/PublicLayout';
import { DashboardLayout, NavItem } from './layouts/DashboardLayout';

// Public Pages
import { LandingPage } from './pages/public/LandingPage';
import { AboutPage } from './pages/public/AboutPage';
import { HowItWorksPage } from './pages/public/HowItWorksPage';
import { ImpactPage } from './pages/public/ImpactPage';
import { LoginPage } from './pages/public/LoginPage';
import { RegisterPage } from './pages/public/RegisterPage';
import { ContactPage } from './pages/public/ContactPage';

// Donor Pages
import { DonorDashboard } from './pages/donor/DonorDashboard';
import { CreateDonationPage } from './pages/donor/CreateDonationPage';
import { MyDonationsPage } from './pages/donor/MyDonationsPage';
import { AvailableRequestsPage } from './pages/donor/AvailableRequestsPage';
import { DonationDetailsPage } from './pages/donor/DonationDetailsPage';
import { DonationTrackingPage } from './pages/donor/DonationTrackingPage';
import { DonorProfilePage } from './pages/donor/DonorProfilePage';

// Shelter Pages
import { ShelterDashboard } from './pages/shelter/ShelterDashboard';
import { CreateRequestPage } from './pages/shelter/CreateRequestPage';
import { MyRequestsPage } from './pages/shelter/MyRequestsPage';
import { MatchedDonationsPage } from './pages/shelter/MatchedDonationsPage';
import { DeliveryConfirmationPage } from './pages/shelter/DeliveryConfirmationPage';
import { ShelterProfilePage } from './pages/shelter/ShelterProfilePage';

// Volunteer Pages
import { VolunteerDashboard } from './pages/volunteer/VolunteerDashboard';
import { AvailableTasksPage } from './pages/volunteer/AvailableTasksPage';
import { AssignedPickupsPage } from './pages/volunteer/AssignedPickupsPage';
import { DeliveryTrackingPage } from './pages/volunteer/DeliveryTrackingPage';
import { CompletedTasksPage } from './pages/volunteer/CompletedTasksPage';
import { VolunteerProfilePage } from './pages/volunteer/VolunteerProfilePage';

// Admin Pages
import { AdminDashboard } from './pages/admin/AdminDashboard';
import { UserManagementPage } from './pages/admin/UserManagementPage';
import { ShelterVerificationPage } from './pages/admin/ShelterVerificationPage';
import { DonationManagementPage } from './pages/admin/DonationManagementPage';
import { RequestManagementPage } from './pages/admin/RequestManagementPage';
import { VolunteerManagementPage } from './pages/admin/VolunteerManagementPage';
import { DeliveryManagementPage } from './pages/admin/DeliveryManagementPage';
import { ReportsAnalyticsPage } from './pages/admin/ReportsAnalyticsPage';

const DONOR_NAV: NavItem[] = [
  { to: '/donor', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/donor/donate', label: 'Create Donation', icon: PackagePlus },
  { to: '/donor/donations', label: 'My Donations', icon: Layers },
  { to: '/donor/requests', label: 'Shelter Requests', icon: Building2 },
  { to: '/donor/tracking', label: 'Donation Tracking', icon: MapPin },
  { to: '/donor/profile', label: 'Profile', icon: UserCircle },
];

const SHELTER_NAV: NavItem[] = [
  { to: '/shelter', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/shelter/requests/new', label: 'Create Request', icon: PackagePlus },
  { to: '/shelter/requests', label: 'My Requests', icon: ClipboardList },
  { to: '/shelter/matches', label: 'Matched Donations', icon: Package },
  { to: '/shelter/confirmations', label: 'Delivery Confirmation', icon: CheckCircle2 },
  { to: '/shelter/profile', label: 'Profile', icon: UserCircle },
];

const VOLUNTEER_NAV: NavItem[] = [
  { to: '/volunteer', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/volunteer/tasks', label: 'Available Tasks', icon: Package },
  { to: '/volunteer/assignments', label: 'Assigned Pickups', icon: ClipboardCheck },
  { to: '/volunteer/tracking', label: 'Delivery Tracking', icon: Truck },
  { to: '/volunteer/completed', label: 'Completed Tasks', icon: CheckCircle2 },
  { to: '/volunteer/profile', label: 'Profile', icon: UserCircle },
];

const ADMIN_NAV: NavItem[] = [
  { to: '/admin', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/admin/users', label: 'User Management', icon: Users },
  { to: '/admin/shelters', label: 'Shelter Verification', icon: ShieldCheck },
  { to: '/admin/donations', label: 'Donation Management', icon: Layers },
  { to: '/admin/requests', label: 'Request Management', icon: ClipboardList },
  { to: '/admin/volunteers', label: 'Volunteer Management', icon: ClipboardCheck },
  { to: '/admin/deliveries', label: 'Delivery Management', icon: Truck },
  { to: '/admin/reports', label: 'Reports & Analytics', icon: BarChart3 },
];

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Public Routes */}
          <Route element={<PublicLayout />}>
            <Route path="/" element={<LandingPage />} />
            <Route path="/about" element={<AboutPage />} />
            <Route path="/how-it-works" element={<HowItWorksPage />} />
            <Route path="/impact" element={<ImpactPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/contact" element={<ContactPage />} />
          </Route>

          {/* Donor Portal */}
          <Route
            path="/donor"
            element={
              <ProtectedRoute allowedRoles={['donor']}>
                <DashboardLayout roleLabel="Donor Portal" navItems={DONOR_NAV} />
              </ProtectedRoute>
            }
          >
            <Route index element={<DonorDashboard />} />
            <Route path="donate" element={<CreateDonationPage />} />
            <Route path="donations" element={<MyDonationsPage />} />
            <Route path="donations/:donationId" element={<DonationDetailsPage />} />
            <Route path="requests" element={<AvailableRequestsPage />} />
            <Route path="tracking" element={<DonationTrackingPage />} />
            <Route path="tracking/:donationId" element={<DonationTrackingPage />} />
            <Route path="profile" element={<DonorProfilePage />} />
          </Route>

          {/* Shelter Portal */}
          <Route
            path="/shelter"
            element={
              <ProtectedRoute allowedRoles={['shelter']}>
                <DashboardLayout roleLabel="Shelter / NGO Portal" navItems={SHELTER_NAV} />
              </ProtectedRoute>
            }
          >
            <Route index element={<ShelterDashboard />} />
            <Route path="requests/new" element={<CreateRequestPage />} />
            <Route path="requests" element={<MyRequestsPage />} />
            <Route path="matches" element={<MatchedDonationsPage />} />
            <Route path="confirmations" element={<DeliveryConfirmationPage />} />
            <Route path="profile" element={<ShelterProfilePage />} />
          </Route>

          {/* Volunteer Portal */}
          <Route
            path="/volunteer"
            element={
              <ProtectedRoute allowedRoles={['volunteer']}>
                <DashboardLayout roleLabel="Volunteer Portal" navItems={VOLUNTEER_NAV} />
              </ProtectedRoute>
            }
          >
            <Route index element={<VolunteerDashboard />} />
            <Route path="tasks" element={<AvailableTasksPage />} />
            <Route path="assignments" element={<AssignedPickupsPage />} />
            <Route path="tracking" element={<DeliveryTrackingPage />} />
            <Route path="completed" element={<CompletedTasksPage />} />
            <Route path="profile" element={<VolunteerProfilePage />} />
          </Route>

          {/* Admin Portal */}
          <Route
            path="/admin"
            element={
              <ProtectedRoute allowedRoles={['admin']}>
                <DashboardLayout roleLabel="Admin Control Center" navItems={ADMIN_NAV} />
              </ProtectedRoute>
            }
          >
            <Route index element={<AdminDashboard />} />
            <Route path="users" element={<UserManagementPage />} />
            <Route path="shelters" element={<ShelterVerificationPage />} />
            <Route path="donations" element={<DonationManagementPage />} />
            <Route path="requests" element={<RequestManagementPage />} />
            <Route path="volunteers" element={<VolunteerManagementPage />} />
            <Route path="deliveries" element={<DeliveryManagementPage />} />
            <Route path="reports" element={<ReportsAnalyticsPage />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
};

export default App;
