import {
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from 'vitest'

import {
  render,
  screen,
  fireEvent,
} from '@testing-library/react'

import { MemoryRouter } from 'react-router-dom'

import DashboardPage from '../pages/DashboardPage'

import type {
  DashboardResponse,
  DailyActivity,
} from '../features/dashboard/types/dashboard'


const mocks = vi.hoisted(() => ({

  useDashboard: vi.fn(),

  refetch: vi.fn(),

}))


vi.mock(
  '../features/auth/hooks/useAuth',

  () => ({

    useAuth: () => ({

      user: {
        id: 1,
        username: 'pratik',
        email: 'pratik@example.com',
      },

      isAuthenticated: true,

    }),

  }),
)


vi.mock(
  '../features/dashboard/hooks/useDashboard',

  () => ({

    useDashboard: mocks.useDashboard,

  }),
)


// Mock chart rendering because JSDOM does not
// calculate browser layout dimensions.

vi.mock(
  '../features/dashboard/components/WeeklyActivityChart',

  () => ({

    WeeklyActivityChart: ({

      activity,

    }: {

      activity: DailyActivity[]

    }) => (

      <div data-testid="weekly-activity-chart">

        {activity.reduce(
          (total, item) => total + item.reps,
          0,
        )} weekly reps

      </div>

    ),

  }),
)


const dashboardData: DashboardResponse = {

  stats: {

    total_workouts: 12,

    active_workouts: 1,

    total_reps: 240,

    total_sets: 24,

    total_duration_seconds: 3600,

  },

  weekly_activity: [

    {
      date: '2027-01-01',
      reps: 30,
      sets: 3,
      duration_seconds: 120,
    },

  ],

  recent_workouts: [

    {

      id: 10,

      exercise_name: 'Squats',

      status: 'completed',

      total_reps: 30,

      completed_sets: 3,

      target_sets: 3,

      duration_seconds: 120,

      started_at: '2027-01-01T10:00:00Z',

      completed_at: '2027-01-01T10:02:00Z',

    },

  ],

  active_workout_id: 42,

}


function renderDashboard() {

  return render(

    <MemoryRouter>

      <DashboardPage />

    </MemoryRouter>,

  )
}


describe('DashboardPage', () => {

  beforeEach(() => {

    vi.clearAllMocks()

    mocks.useDashboard.mockReturnValue({

      data: dashboardData,

      isPending: false,

      isError: false,

      isFetching: false,

      refetch: mocks.refetch,

    })

  })


  it('displays authenticated username', () => {

    renderDashboard()

    expect(

      screen.getByRole('heading', {
        name: /welcome back, pratik/i,
      }),

    ).toBeInTheDocument()

  })


  it('displays workout statistics', () => {

    renderDashboard()

    expect(
      screen.getByText('12'),
    ).toBeInTheDocument()

    expect(
      screen.getByText('240'),
    ).toBeInTheDocument()

    expect(
      screen.getByText('24'),
    ).toBeInTheDocument()

    expect(
      screen.getByText('1h 0m'),
    ).toBeInTheDocument()

  })


  it('displays weekly workout activity', () => {

    renderDashboard()

    expect(

      screen.getByTestId(
        'weekly-activity-chart',
      ),

    ).toHaveTextContent(
      '30 weekly reps',
    )

  })


  it('displays recent workouts', () => {

    renderDashboard()

    expect(
      screen.getByText('Squats'),
    ).toBeInTheDocument()

    expect(
      screen.getByText('completed'),
    ).toBeInTheDocument()

    expect(
      screen.getByText(/30 reps/i),
    ).toBeInTheDocument()

  })


  it('displays resume workout link', () => {

    renderDashboard()

    expect(

      screen.getByRole('link', {
        name: /resume workout/i,
      }),

    ).toHaveAttribute(
      'href',
      '/workouts/live/42',
    )

  })


  it('hides resume action when no workout is active', () => {

    mocks.useDashboard.mockReturnValue({

      data: {

        ...dashboardData,

        active_workout_id: null,

        stats: {

          ...dashboardData.stats,

          active_workouts: 0,

        },

      },

      isPending: false,

      isError: false,

      isFetching: false,

      refetch: mocks.refetch,

    })


    renderDashboard()


    expect(

      screen.queryByRole('link', {
        name: /resume workout/i,
      }),

    ).not.toBeInTheDocument()

  })


  it('displays loading state', () => {

    mocks.useDashboard.mockReturnValue({

      data: undefined,

      isPending: true,

      isError: false,

      isFetching: true,

      refetch: mocks.refetch,

    })


    renderDashboard()


    expect(

      screen.getByRole('status'),

    ).toBeInTheDocument()

  })


  it('displays error state and retries request', () => {

    mocks.useDashboard.mockReturnValue({

      data: undefined,

      isPending: false,

      isError: true,

      isFetching: false,

      refetch: mocks.refetch,

    })


    renderDashboard()


    expect(

      screen.getByText(
        'Unable to load dashboard',
      ),

    ).toBeInTheDocument()


    fireEvent.click(

      screen.getByRole('button', {
        name: /try again/i,
      }),

    )


    expect(
      mocks.refetch,
    ).toHaveBeenCalledTimes(1)

  })


  it('displays empty workout history', () => {

    mocks.useDashboard.mockReturnValue({

      data: {

        ...dashboardData,

        recent_workouts: [],

      },

      isPending: false,

      isError: false,

      isFetching: false,

      refetch: mocks.refetch,

    })


    renderDashboard()


    expect(

      screen.getByText('No workouts yet'),

    ).toBeInTheDocument()

  })


  it('refreshes dashboard statistics', () => {

    renderDashboard()


    fireEvent.click(

      screen.getByRole('button', {

        name: /refresh dashboard/i,

      }),

    )


    expect(
      mocks.refetch,
    ).toHaveBeenCalledTimes(1)

  })


  it('preserves cached data when refresh fails', () => {

    mocks.useDashboard.mockReturnValue({

      data: dashboardData,

      isPending: false,

      isError: true,

      isFetching: false,

      refetch: mocks.refetch,

    })


    renderDashboard()


    expect(

      screen.getByRole('alert'),

    ).toHaveTextContent(
      'Showing your last available statistics',
    )


    expect(
      screen.getByText('240'),
    ).toBeInTheDocument()

  })

})