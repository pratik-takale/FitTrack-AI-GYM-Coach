import {

  useEffect,

  useRef,

} from 'react'

import {

  drawSkeleton,

} from '../utils/draw-skeleton'

import type {

  PoseDetectionFrame,

} from '../types/pose'


interface PoseOverlayProps {

  frame: PoseDetectionFrame | null

}


export function PoseOverlay({

  frame,

}: PoseOverlayProps) {

  const canvasRef =
    useRef<HTMLCanvasElement>(null)


  useEffect(() => {

    const canvas = canvasRef.current


    if (!canvas) {
      return
    }


    drawSkeleton(

      canvas,

      frame,

    )

  }, [frame])


  return (

    <canvas

      ref={canvasRef}

      aria-hidden="true"

      className="pointer-events-none absolute inset-0 h-full w-full scale-x-[-1] object-contain"

    />

  )
}