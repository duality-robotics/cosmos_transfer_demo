from peregrine.twins import ScenarioScript
import pathlib
import falcon_vision
from dupy_utils.classes import PrimitiveComponent
import os
import shutil
import dupy_unreal as dupy


OUT_DIR = pathlib.Path(__file__).parent / "Output"
OUT_DIR.mkdir(exist_ok=True)
shutil.rmtree(OUT_DIR, ignore_errors=True)
os.makedirs(OUT_DIR, exist_ok=True)


def assign_custom_data_to_everything():
    for i, a in enumerate(dupy.get_simulation_world().get_actors()):
        for c in a.get_components_by_class(PrimitiveComponent):
            print(f"Setting custom data for {a.get_name()}")
            c.SetCustomPrimitiveDataFloat(0, float(i + 1))


class VideoRecorder(ScenarioScript):
    def begin_play(self):
        super().begin_play()
        self.camera = falcon_vision.load_camera(
            "CaptureSensor_BP_C_0", with_h264_support=True, with_edge_support=True, with_uv_support=True)
        self.recording = False
        self.color_writer = None
        self.seg_writer = None
        self.depth_writer = None
        self.edge_writer = None
        self.first = True
        self.rate = falcon_vision.Rate(24)
        self.video_idx = 0
        self.mode = "mp4"  # "rtp" or "mp4"
        self.frame_count = 0

    def start_recording(self):
        self.recording = True
        if self.color_writer is None:
            self.color_writer = falcon_vision.VideoMP4(OUT_DIR / f"color_{self.video_idx}.mp4", frame_rate_hz=self.rate.rate_hz)
        else:
            self.color_writer.restart(OUT_DIR / f"color_{self.video_idx}.mp4", frame_rate_hz=self.rate.rate_hz)
        if self.seg_writer is None:
            self.seg_writer = falcon_vision.VideoMP4(OUT_DIR / f"segmentation_{self.video_idx}.mp4", frame_rate_hz=self.rate.rate_hz)
        else:
            self.seg_writer.restart(OUT_DIR / f"segmentation_{self.video_idx}.mp4", frame_rate_hz=self.rate.rate_hz)
        if self.depth_writer is None:
            self.depth_writer = falcon_vision.VideoMP4(OUT_DIR / f"depth_{self.video_idx}.mp4", frame_rate_hz=self.rate.rate_hz)
        else:
            self.depth_writer.restart(OUT_DIR / f"depth_{self.video_idx}.mp4", frame_rate_hz=self.rate.rate_hz)
        if self.edge_writer is None:
            self.edge_writer = falcon_vision.VideoMP4(OUT_DIR / f"edge_{self.video_idx}.mp4", frame_rate_hz=self.rate.rate_hz)
        else:
            self.edge_writer.restart(OUT_DIR / f"edge_{self.video_idx}.mp4", frame_rate_hz=self.rate.rate_hz)
        self.video_idx += 1
    
    def tick(self, delta_time):
        super().tick(delta_time)
        pawn = self.get_world().get_player_pawn()
        if self.first:
            self.first = False
            assign_custom_data_to_everything()
        if self.recording and self.rate.tick(delta_time):
            self.camera.render()
            self.color_writer.add_frame(self.camera.color_uav)
            self.seg_writer.add_frame(self.camera.category_preview_uav)
            self.depth_writer.add_frame(self.camera.depth_preview_uav)
            self.edge_writer.add_frame(self.camera.edge_uav)
            self.frame_count += 1
        if pawn is not None and pawn.input.was_key_pressed('h') and not self.recording:
            self.start_recording()
        if self.frame_count >= 3 * self.rate.rate_hz:
            self.stop_recording()
            self.start_recording()
            self.frame_count = 0

    def end_play(self):
        super().end_play()
        if self.recording:
            self.stop_recording()

    def stop_recording(self):
        self.recording = False
        self.color_writer.close()
        self.seg_writer.close()
        self.depth_writer.close()
        self.edge_writer.close()

