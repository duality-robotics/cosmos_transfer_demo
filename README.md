# cosmos_transfer_demo



## Prerequisites

### Falcon
Install FalconSim 5.4+.
Install ffmpeg.
Download and copy to the `Twins` folder the following twins:
 - Sedona
 - FixedBase

## Generating videos from Falcon.

Run the scenario `VideoRecorder` to record a video, press `h` to start recording and `h` again to stop recording. This will start a recording with the following video streams  (the ones supported by cosmos transfer):
 - Color
 - Segmentation
 - Depth
 - Edge

The videos will be saved in the `Output` folder, each one will be 3 seconds long and 24 fps, they are low resolution by design as cosmos transfer performance highly depends on the input resolution of the video.

Note each time you run the VideoRecorder scenario, the Output folder will be emptied.

