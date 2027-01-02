import {

  describe,

  expect,

  it,

} from 'vitest'

import {

  createPosePerformanceMonitor,

} from '../features/pose/utils/pose-performance'


describe('Pose performance monitor', () => {

  it('initializes with zero metrics', () => {

    const monitor =
      createPosePerformanceMonitor(0)


    expect(

      monitor.getMetrics(),

    ).toEqual({

      fps: 0,

      averageInferenceMs: 0,

      processedFrames: 0,

    })

  })


  it('calculates inference FPS', () => {

    const monitor =
      createPosePerformanceMonitor(0)


    for (let index = 1; index <= 10; index++) {

      monitor.record(

        index * 100,

        20,

      )

    }


    expect(

      monitor.getMetrics().fps,

    ).toBe(10)


    expect(

      monitor.getMetrics().processedFrames,

    ).toBe(10)

  })


  it('calculates average inference latency', () => {

    const monitor =
      createPosePerformanceMonitor(0)


    monitor.record(250, 10)

    monitor.record(500, 20)

    monitor.record(750, 30)

    monitor.record(1000, 40)


    expect(

      monitor.getMetrics().averageInferenceMs,

    ).toBe(25)

  })


  it('rejects invalid performance samples', () => {

    const monitor =
      createPosePerformanceMonitor(0)


    monitor.record(100, Number.NaN)

    monitor.record(200, -10)


    expect(

      monitor.getMetrics().processedFrames,

    ).toBe(0)


    monitor.record(1000, 20)


    expect(

      monitor.getMetrics().processedFrames,

    ).toBe(1)

  })


  it('resets measurement window but preserves total frames', () => {

    const monitor =
      createPosePerformanceMonitor(0)


    monitor.record(500, 20)

    monitor.record(1000, 30)


    monitor.resetWindow(2000)


    expect(

      monitor.getMetrics(),

    ).toEqual({

      fps: 0,

      averageInferenceMs: 0,

      processedFrames: 2,

    })


    monitor.record(3000, 40)


    expect(

      monitor.getMetrics().processedFrames,

    ).toBe(3)


    expect(

      monitor.getMetrics().averageInferenceMs,

    ).toBe(40)

  })

})