import {
  describe,
  it,
  expect,
} from 'vitest'

import {
  render,
  screen,
} from '@testing-library/react'

import userEvent from '@testing-library/user-event'

import { Input } from '../components/ui/Input'


describe('Input component', () => {

  it('renders an accessible input label', () => {

    render(
      <Input label="Email address" />,
    )

    expect(
      screen.getByLabelText('Email address'),
    ).toBeInTheDocument()

  })


  it('accepts user input', async () => {

    const user = userEvent.setup()

    render(
      <Input label="Username" />,
    )

    const input =
      screen.getByLabelText('Username')

    await user.type(input, 'pratik')

    expect(input).toHaveValue('pratik')

  })


  it('displays validation errors', () => {

    render(
      <Input
        label="Email"
        error="Invalid email address"
      />,
    )

    expect(
      screen.getByRole('alert'),
    ).toHaveTextContent(
      'Invalid email address',
    )

    const input =
      screen.getByLabelText('Email')

    expect(input).toHaveAttribute(
      'aria-invalid',
      'true',
    )

    expect(input).toHaveAccessibleDescription(
      'Invalid email address',
    )

  })

})