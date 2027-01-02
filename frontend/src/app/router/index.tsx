
import {
  createBrowserRouter,
} from 'react-router-dom'
import LiveWorkoutPage from '../../pages/LiveWorkoutPage'
import RootLayout from '../../components/layout/RootLayout'
import DashboardPage from '../../pages/DashboardPage'
import DashboardLayout from '../../components/layout/DashboardLayout'

import HomePage from '../../pages/HomePage'
import ExercisesPage from '../../pages/ExercisesPage'
import LoginPage from '../../pages/LoginPage'
import WorkoutPlannerPage from '../../pages/WorkoutPlannerPage'
import RegisterPage from '../../pages/RegisterPage'

import PlaceholderPage from '../../pages/PlaceholderPage'
import LogoutPage from '../../pages/LogoutPage'

import ProfilePage from '../../pages/ProfilePage'
import NotFoundPage from '../../pages/NotFoundPage'

import ProtectedRoute from './ProtectedRoute'

import GuestRoute from './GuestRoute'

import {
  ROUTES,
} from '../../constants/routes'


export const router = createBrowserRouter([

  // --------------------------------------------------
  // Public Routes
  // --------------------------------------------------

  {
    element: <RootLayout />,

    children: [

      {
        path: ROUTES.HOME,

        element: <HomePage />,
      },


      // Guest-only authentication routes.

      {
        element: <GuestRoute />,

        children: [

          {
            path: ROUTES.LOGIN,

            element: <LoginPage />,
          },

          {
            path: ROUTES.REGISTER,

            element: <RegisterPage />,
          },

        ],
      },


      // Unknown routes.

      {
        path: '*',

        element: <NotFoundPage />,
      },

    ],
  },


  // --------------------------------------------------
  // Protected Dashboard Routes
  // --------------------------------------------------

  {
    element: <ProtectedRoute />,

    children: [

      {
        element: <DashboardLayout />,

        children: [

          {
  path: ROUTES.DASHBOARD,
  element: <DashboardPage />,
},

          {
  path: ROUTES.EXERCISES,
  element: <ExercisesPage />,
},

         {
  path: ROUTES.WORKOUTS,
  element: <WorkoutPlannerPage />,
}, 

          {
  path: ROUTES.LIVE_WORKOUT,
  element: <LiveWorkoutPage />,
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

  element: <ProfilePage />,
},
        {
  path: ROUTES.LOGOUT,

  element: <LogoutPage />,
},
        ],
      },

    ],
  },

])