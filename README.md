# Cosmos Transfer Demo

## Prerequisites

### Falcon
Install FalconSim 5.4+.
Install ffmpeg.
Download and copy to the `Twins` folder the following twins:
 - Sedona
 - FixedBase

### Cosmos-Transfer1

To install and run inference, these are the minimum requirements from a hardware and software standpoint
#### Hardware Requirements
- CPU: Any x86_64 processor
- RAM: ~85 GB
- GPU: NVidia with Ampere architecture or newer; A100-40GB GPUs is 
    - Recommended specs are NVidia H100-80GB or A100-80GB for inference
    - Consider a multi-gpu setup (cloud gpu for larger models and demanding workloads)
- Storage: > 300GB (If we’re running inference using the 7B parameter weights)

#### Software Requirements
- Operating System: Linux (only tested on Ubuntu 24.04, 22.04)
- Conda

#### Installing Cosmos-Transfer1 Prerequisites
- Clone the cosmos-transfer1 repository from github.
- Edit the cosmos-transfer1.yaml file. Find the CUDA dependencies and make sure they all reflect 12.8
- Follow the instructions in [INSTALL.md](https://github.com/nvidia-cosmos/cosmos-transfer1/blob/main/INSTALL.md)
    - Instead of vllm==0.9.0, use vllm==0.10.0 (this avoids a compatibility issue later on)
- Build and install apex (will need for amp_C)
- Install nvidia cudnn=9 in the conda environment

## Generating videos from Falcon.
Run the scenario `VideoRecorder` to record a video, press `h` to start recording and `h` again to stop recording. This will start a recording with the following video streams  (the ones supported by cosmos transfer):
 - Color
 - Segmentation
 - Depth
 - Edge

The videos will be saved in the `Output` folder, each one will be 3 seconds long and 24 fps, they are low resolution by design as cosmos transfer performance highly depends on the input resolution of the video.

Note each time you run the VideoRecorder scenario, the Output folder will be emptied.

## Running Inference

For single view transfer, the model expects one input (ideally an rgb) video. Giving an rgb video here grounds the model to the input it infers; however we can always give it a segmentation or edge input as the input video, and it still works; just that the output can be very unpredictable.

For a control net, we can use any of the following inputs:
- Vis: a blurred version of the original input video
- Edge: a video which represents the edges in the input video
- Depth: a video which represents the scene depth in the input video
- Segmentation: a video which assigns certain color ids to objects in the input video
- All the videos must be of the same resolution, frame rate and length

A typical control net specification is stored in a json and can look like this:
```
{
    "prompt": "The video is set in a modern, well-lit office environment with a sleek, minimalist design. ...",
    "input_video_path" : "assets/example1_input_video.mp4",
    "edge": {
        "control_weight": 1.0
    }
}
```
where the “input_video_path” is the path to the input video, and the control nets to be used can be specified using the specification:
```
"ctrl_type": {
        "control_weight": <value between 0.0 to 1.0>
    }
```
If you pass the json file as is the case in the example, the model will generate the “edge” control net on its own and use it as an input to generate the final output.

However, if we do have our own input video which we would like to use as a control net, as would be the case with a typical falcon situation, we can modify the json in the following way:
```
{
    "prompt": "The video is set in a modern, well-lit office environment with a sleek, minimalist design. ...",
    "input_video_path" : "assets/example1_input_video.mp4",
    "control_type": {
        "input_control": "/path/to/control/video",
        "control_weight": 1.0
    }
}
```

This setup was able to consistently generate outputs based on the input videos. 

> [!NOTE]
> Any configuration with more than one control net video made the model run out of VRAM and crash. 

> [!NOTE]
> Successful output generation depends on the following factors:
> - Resolution of the video
> - Length of the video
> - Frame rate at which the video was recorded
> - On the machine we had, any video above 640p and/or over 150 frames was guaranteed to generate an out of memory error.

## Command Template
Before executing the snippet, ensure that you are in the cosmos-transfer1 root.
```
export CUDA_VISIBLE_DEVICES="${CUDA_VISIBLE_DEVICES:=0}"
export CHECKPOINT_DIR="${CHECKPOINT_DIR:=./checkpoints}"
export NUM_GPU="${NUM_GPU:=1}"
PYTHONPATH=$(pwd) torchrun --nproc_per_node=$NUM_GPU --nnodes=1 --node_rank=0 cosmos_transfer1/diffusion/inference/transfer.py \
    --checkpoint_dir $CHECKPOINT_DIR \
    --video_save_folder path/to/the/video/out/folder \ 
    --controlnet_specs path/to/the/controlnet/config/json \
    --offload_text_encoder_model \
    --offload_guardrail_models \
    --num_gpus $NUM_GPU
```
### Command Flags
Flags here can be passed to the template command above in the following format: `--flag_name flag_val`

```
"num_input_frames":                 1,
"sigma_max":                        80.0,
"blur_strength":                    "medium",
"canny_threshold":                  "medium",
"controlnet_specs":                 "assets/tron/tron_single_control.json",
"is_av_sample":                     false,
"checkpoint_dir":                   "checkpoints",
"tokenizer_dir":                    "Cosmos-Tokenize1-CV8x8x8-720p",
"video_save_name":                  "output",
"video_save_folder":                "outputs/tron",
"batch_input_path":                 null,
"batch_size":                       1, 
"num_steps":                        35,
"guidance":                         5,
"fps":                              24,
"seed":                             1,
"num_gpus":                         1,
"offload_diffusion_transformer":    true,
"offload_text_encoder_model":       true,
"offload_guardrail_models":         true,
"upsample_prompt":                  false,
"offload_prompt_upsampler":         false,
"use_distilled":                    false,
"save_input_noise":                 false,
"benchmark":                        false
```