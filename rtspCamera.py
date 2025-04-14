import threading
import ffmpeg
import numpy as np
import cv2
from queue import Queue, Empty


class Camera:
    def __init__(self, source):
        self.source = source
        self.frame_queue = Queue(maxsize=10)  # 队列用于存储最新帧，限制大小以防止内存溢出
        self.args = {
            "rtsp_transport": "tcp",
            "fflags": "nobuffer",
            "flags": "low_delay"
        }
        # self.cap_info = self._get_stream_info()
        # self.width = self.cap_info['width']
        # self.height = self.cap_info['height']
        self.width = 1920
        self.height = 1080
        # self.fps = self._calculate_fps(self.cap_info['r_frame_rate'])
        self.running = False
        self.thread = None

    def _get_stream_info(self):
        probe = ffmpeg.probe(self.source)
        return next(x for x in probe['streams'] if x['codec_type'] == 'video')

    @staticmethod
    def _calculate_fps(frame_rate_str):
        up, down = frame_rate_str.split('/')
        return int(up) / int(down)

    def start(self):
        """启动读取线程"""
        if self.running:
            print("Already running")
            return
        self.running = True
        self.thread = threading.Thread(target=self._read_frames)
        self.thread.start()

    def stop(self):
        """停止读取线程"""
        self.running = False
        if self.thread is not None and self.thread.is_alive():
            self.thread.join()

    def _read_frames(self):
        process = (
            ffmpeg
            .input(self.source, **self.args)
            .output('pipe:', format='rawvideo', pix_fmt='rgb24')
            .overwrite_output()
            .run_async(pipe_stdout=True)
        )
        try:
            while self.running:
                in_bytes = process.stdout.read(self.width * self.height * 3)
                if not in_bytes:
                    print('Read None')
                    continue
                frame = (
                    np
                    .frombuffer(in_bytes, np.uint8)
                    .reshape([self.height, self.width, 3])
                )
                # 将帧放入队列，如果队列已满，则替换最旧的帧
                if self.frame_queue.full():
                    self.frame_queue.get_nowait()
                self.frame_queue.put_nowait(frame)
        finally:
            process.kill()

    def get_latest_frame(self):
        """获取最新一帧图像，如果队列为空则返回None"""
        try:
            return self.frame_queue.get_nowait()
        except Empty:
            return None


# 使用示例
if __name__ == "__main__":
    camera = Camera('rtsp://admin:wa123456@192.168.1.21:554/Streaming/Channels/101')
    camera.start()

    try:
        while True:
            frame = camera.get_latest_frame()
            # print(frame)
            if frame is not None:
                frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                cv2.imshow("Camera Feed", frame_bgr)
            if cv2.waitKey(1) == ord('q'):
                break
    finally:
        camera.stop()
        cv2.destroyAllWindows()