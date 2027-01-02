import {
  describe,
  it,
  expect,
} from 'vitest'

import {
  loginSchema,
} from '../features/auth/schemas/login.schema'

import {
  registerSchema,
} from '../features/auth/schemas/register.schema'


const validRegistration = {
  username: 'pratik',
  email: 'pratik@example.com',
  password: 'TestPassword123!',
  confirmPassword: 'TestPassword123!',
}


describe('Login validation', () => {

  it('accepts valid login credentials', () => {

    const result = loginSchema.safeParse({
      email: 'pratik@example.com',
      password: 'TestPassword123!',
    })

    expect(result.success).toBe(true)

  })


  it('rejects invalid email addresses', () => {

    const result = loginSchema.safeParse({
      email: 'invalid-email',
      password: 'TestPassword123!',
    })

    expect(result.success).toBe(false)

  })


  it('rejects empty passwords', () => {

    const result = loginSchema.safeParse({
      email: 'pratik@example.com',
      password: '',
    })

    expect(result.success).toBe(false)

  })

})


describe('Registration validation', () => {

  it('accepts valid registration data', () => {

    const result = registerSchema.safeParse(
      validRegistration,
    )

    expect(result.success).toBe(true)

  })


  it('rejects short passwords', () => {

    const result = registerSchema.safeParse({
      ...validRegistration,

      password: 'short',

      confirmPassword: 'short',
    })

    expect(result.success).toBe(false)

  })


  it('rejects mismatched passwords', () => {

    const result = registerSchema.safeParse({
      ...validRegistration,

      confirmPassword: 'DifferentPassword123!',
    })

    expect(result.success).toBe(false)

  })


  it('rejects invalid usernames', () => {

    const result = registerSchema.safeParse({
      ...validRegistration,

      username: 'pratik@123',
    })

    expect(result.success).toBe(false)

  })

})