import {
  describe,
  expect,
  it,
} from 'vitest'

import {

  formatDuration,

  formatNumber,

  formatActivityDate,

} from '../features/dashboard/utils/format'


describe('Dashboard formatting utilities', () => {

  it('formats zero duration', () => {

    expect(
      formatDuration(0),
    ).toBe('0s')

  })


  it('formats seconds', () => {

    expect(
      formatDuration(45),
    ).toBe('45s')

  })


  it('formats minutes', () => {

    expect(
      formatDuration(125),
    ).toBe('2m')

  })


  it('formats hours and minutes', () => {

    expect(
      formatDuration(3660),
    ).toBe('1h 1m')

  })


  it('prevents negative durations', () => {

    expect(
      formatDuration(-20),
    ).toBe('0s')

  })


  it('formats numbers', () => {

    expect(
      formatNumber(1000),
    ).toBe(
      new Intl.NumberFormat().format(1000),
    )

  })


  it('formats activity dates using UTC', () => {

    const expected =
      new Intl.DateTimeFormat(
        undefined,
        {
          weekday: 'short',
          timeZone: 'UTC',
        },
      ).format(
        new Date('2027-01-01T00:00:00Z'),
      )

    expect(
      formatActivityDate('2027-01-01'),
    ).toBe(expected)

  })

})