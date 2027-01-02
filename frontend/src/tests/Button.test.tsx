import {
  describe,
  it,
  expect,
  vi,
} from 'vitest'

import {
  render,
  screen,
} from '@testing-library/react'

import userEvent from '@testing-library/user-event'

import { Button } from '../components/ui/Button'


describe('Button component', () => {

  it('renders button text', () => {

    render(<Button>Start Workout</Button>)

    expect(
      screen.getByRole('button', {
        name: 'Start Workout',
      }),
    ).toBeInTheDocument()

  })


  it('handles click events', async () => {

    const user = userEvent.setup()

    const onClick = vi.fn()

    render(
      <Button onClick={onClick}>
        Start Workout
      </Button>,
    )

    await user.click(
      screen.getByRole('button'),
    )

    expect(onClick).toHaveBeenCalledTimes(1)

  })


  it('disables the button while loading', () => {

    render(
      <Button loading>
        Processing
      </Button>,
    )

    const button = screen.getByRole('button')

    expect(button).toBeDisabled()

    expect(button).toHaveAttribute(
      'aria-busy',
      'true',
    )

  })


  it('prevents clicks when disabled', async () => {

    const user = userEvent.setup()

    const onClick = vi.fn()

    render(
      <Button
        disabled
        onClick={onClick}
      >
        Disabled
      </Button>,
    )

    await user.click(
      screen.getByRole('button'),
    )

    expect(onClick).not.toHaveBeenCalled()

  })

})