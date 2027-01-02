import {
  describe,
  it,
  expect,
  beforeEach,
} from 'vitest'

import {
  tokenManager,
} from '../lib/token-manager'


describe('Token Manager', () => {

  beforeEach(() => {
    tokenManager.clearAccessToken()
  })


  it('stores and retrieves access tokens', () => {

    tokenManager.setAccessToken(
      'test-access-token',
    )

    expect(
      tokenManager.getAccessToken(),
    ).toBe('test-access-token')

    expect(
      tokenManager.hasAccessToken(),
    ).toBe(true)

  })


  it('clears access tokens', () => {

    tokenManager.setAccessToken(
      'test-access-token',
    )

    tokenManager.clearAccessToken()

    expect(
      tokenManager.getAccessToken(),
    ).toBeNull()

    expect(
      tokenManager.hasAccessToken(),
    ).toBe(false)

  })

})