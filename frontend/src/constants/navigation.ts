import {
  LayoutDashboard,
  Dumbbell,
  Activity,
  History,
  ChartNoAxesCombined,
  Settings,
} from 'lucide-react'

import { ROUTES } from './routes'

export const DASHBOARD_NAVIGATION = [
  {
    label: 'Dashboard',
    path: ROUTES.DASHBOARD,
    icon: LayoutDashboard,
  },
  {
    label: 'Exercises',
    path: ROUTES.EXERCISES,
    icon: Dumbbell,
  },
  {
    label: 'Workouts',
    path: ROUTES.WORKOUTS,
    icon: Activity,
  },
  {
    label: 'History',
    path: ROUTES.HISTORY,
    icon: History,
  },
  {
    label: 'Analytics',
    path: ROUTES.ANALYTICS,
    icon: ChartNoAxesCombined,
  },
  {
    label: 'Settings',
    path: ROUTES.SETTINGS,
    icon: Settings,
  },
] as const