import {

  mkdir,

  cp,

  stat,

  writeFile,

  rename,

  rm,

} from 'node:fs/promises'

import { join } from 'node:path'

import { fileURLToPath } from 'node:url'


const root = fileURLToPath(
  new URL('../', import.meta.url),
)


const wasmSource = join(

  root,

  'node_modules',

  '@mediapipe',

  'tasks-vision',

  'wasm',

)


const wasmDestination = join(

  root,

  'public',

  'mediapipe',

  'wasm',

)


const modelDirectory = join(

  root,

  'public',

  'models',

)


const modelPath = join(

  modelDirectory,

  'pose_landmarker_lite.task',

)


const modelUrl =

  'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task'


async function prepareAssets() {

  await mkdir(wasmDestination, {
    recursive: true,
  })


  await mkdir(modelDirectory, {
    recursive: true,
  })


  await cp(

    wasmSource,

    wasmDestination,

    {
      recursive: true,
      force: true,
    },

  )


  console.log('MediaPipe WASM files prepared.')


  const existingModel =
    await stat(modelPath).catch(() => null)


  if (existingModel?.isFile() && existingModel.size > 0) {

    console.log('Pose model already exists.')

    return

  }


  console.log('Downloading pose model...')


  const response = await fetch(modelUrl, {

    signal: AbortSignal.timeout(120_000),

  })


  if (!response.ok) {

    throw new Error(

      `Model download failed: ${response.status}`,

    )

  }


  const temporaryPath = `${modelPath}.tmp`


  try {

    const data = Buffer.from(

      await response.arrayBuffer(),

    )


    if (data.length === 0) {

      throw new Error('Downloaded model is empty.')

    }


    await writeFile(temporaryPath, data)

    await rename(temporaryPath, modelPath)

  } finally {

    await rm(temporaryPath, {
      force: true,
    })

  }


  console.log('Pose model downloaded successfully.')

}


prepareAssets().catch((error) => {

  console.error(error)

  process.exitCode = 1

})