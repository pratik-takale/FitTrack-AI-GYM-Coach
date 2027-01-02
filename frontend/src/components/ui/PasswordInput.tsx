import {
  forwardRef,
  useState,
} from 'react'

import type {
  ComponentPropsWithoutRef,
} from 'react'

import {
  Eye,
  EyeOff,
} from 'lucide-react'

import { Input } from './Input'

import { cn } from '../../utils/cn'


type PasswordInputProps = Omit<
  ComponentPropsWithoutRef<typeof Input>,
  'type'
> & {
  label: string
}


export const PasswordInput = forwardRef<
  HTMLInputElement,
  PasswordInputProps
>(function PasswordInput(
  {
    className,
    ...props
  },
  ref,
) {

  const [visible, setVisible] =
    useState(false)

  return (
    <div className="relative">

      <Input
        {...props}
        ref={ref}
        type={visible ? 'text' : 'password'}
        className={cn(
          'pr-12',
          className,
        )}
      />

      <button
        type="button"
        disabled={props.disabled}
        aria-label={
          visible
            ? 'Hide password'
            : 'Show password'
        }
        onClick={() =>
          setVisible((previous) => !previous)
        }
        className="absolute right-3 top-9 flex h-7 w-7 items-center justify-center rounded-md text-muted hover:text-primary"
      >

        {visible ? (
          <EyeOff size={18} />
        ) : (
          <Eye size={18} />
        )}

      </button>

    </div>
  )
})