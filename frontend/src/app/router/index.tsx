import { createBrowserRouter } from 'react-router-dom'

import RootLayout from '../../components/layout/RootLayout'

import DashboardLayout from '../../components/layout/DashboardLayout'

import HomePage from '../../pages/HomePage'

import PlaceholderPage from '../../pages/PlaceholderPage'

import NotFoundPage from '../../pages/NotFoundPage'

import { ROUTES } from '../../constants/routes'


export const router = createBrowserRouter([

  // Public routes

  {
    element: <RootLayout />,

    children: [
      {
        path: ROUTES.HOME,
        element: <HomePage />,
      },

      {
        path: ROUTES.LOGIN,
        element: (
          <PlaceholderPage
            title="Login"
            description="Sign in to your FitTrack account."
          />
        ),
      },

      {
        path: ROUTES.REGISTER,
        element: (
          <PlaceholderPage
            title="Register"
            description="Create your FitTrack account."
          />
        ),
      },

      {
        path: '*',
        element: <NotFoundPage />,
      },
    ],
  },

  // Dashboard routes
  // Authentication guards will be added on Day 10.

  {
    element: <DashboardLayout />,

    children: [
      {
        path: ROUTES.DASHBOARD,
        element: (
          <PlaceholderPage
            title="Dashboard"
            description="View your workout performance."
          />
        ),
      },

      {
        path: ROUTES.EXERCISES,
        element: (
          <PlaceholderPage
            title="Exercise Library"
            description="Explore supported exercises."
          />
        ),
      },

      {
        path: ROUTES.WORKOUTS,
        element: (
          <PlaceholderPage
            title="Workout Planner"
            description="Plan your exercise sessions."
          />
        ),
      },

      {
        path: ROUTES.LIVE_WORKOUT,
        element: (
          <PlaceholderPage
            title="Live Workout"
            description="Real-time pose detection and AI coaching."
          />
        ),
      },

      {
        path: ROUTES.HISTORY,
        element: (
          <PlaceholderPage
            title="Workout History"
            description="Review your previous workouts."
          />
        ),
      },

      {
        path: ROUTES.ANALYTICS,
        element: (
          <PlaceholderPage
            title="Analytics"
            description="Analyze your fitness progress."
          />
        ),
      },

      {
        path: ROUTES.SETTINGS,
        element: (
          <PlaceholderPage
            title="Settings"
            description="Manage application preferences."
          />
        ),
      },
    ],
  },
])