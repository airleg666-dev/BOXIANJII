import threading
import logging
import sys
import time
import cv2
import numpy as np
import msvcrt
from ctypes import *
from queue import Queue, Empty

sys.path.append("./MvImport")
from MvImport.MvCameraControl_class import *

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# 回调取图采集
winfun_ctype = WINFUNCTYPE
stFrameInfo = POINTER(MV_FRAME_OUT_INFO_EX)
pData = POINTER(c_ubyte)
FrameInfoCallBack = winfun_ctype(None, pData, stFrameInfo, c_void_p)

class hikCamera:

    def __init__(self, ip, async_mode=False):
        self._ip = ip
        self._logger = logging.getLogger('Hik Camera Module {0}'.format(self._ip))
        self._camera = None
        self._thread = None
        self._running = False
        self._frame_queue = Queue(maxsize=3)
        self.async_mode = async_mode
        self.device_init_done = False

        self._get_device()

    def start(self):
        """启动读取线程"""
        if self._running or self.async_mode:
            self._logger.info("Already running")
            return
        self._running = True
        self._thread = threading.Thread(target=self._read_frames)
        self._thread.start()
        self._logger.info('Started')

    def stop(self):
        """停止读取线程"""
        self._running = False
        if self._thread is not None and self._thread.is_alive():
            self._thread.join()

        # 停止取流
        ret = self._camera.MV_CC_StopGrabbing()
        if ret != 0:
            self._logger.error("Stop grabbing fail! ret[0x%x]" % ret)
        # 关闭设备
        ret = self._camera.MV_CC_CloseDevice()
        if ret != 0:
            self._logger.error("Close deivce fail! ret[0x%x]" % ret)
        # 销毁句柄
        ret = self._camera.MV_CC_DestroyHandle()
        if ret != 0:
            self._logger.error("Destroy handle fail! ret[0x%x]" % ret)
        self._logger.info('Stopped')

    def _get_device(self):
        MvCamera.MV_CC_Initialize()
        tlayerType = MV_GIGE_DEVICE
        deviceList = MV_CC_DEVICE_INFO_LIST()
        # 枚举设备
        ret = MvCamera.MV_CC_EnumDevices(tlayerType, deviceList)
        if ret != 0:
            self._logger.error("Enum devices fail! ret[0x%x]" % ret)
            return
        if deviceList.nDeviceNum == 0:
            self._logger.error("Find no device!")
            return

        for i in range(0, deviceList.nDeviceNum):
            mvcc_dev_info = cast(deviceList.pDeviceInfo[i], POINTER(MV_CC_DEVICE_INFO)).contents
            # 判断是否为网口相机
            if mvcc_dev_info.nTLayerType == MV_GIGE_DEVICE:
                nip1_1 = ((mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0xff000000) >> 24)
                nip1_2 = ((mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x00ff0000) >> 16)
                nip1_3 = ((mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x0000ff00) >> 8)
                nip1_4 = (mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x000000ff)
                device_ip = "%d.%d.%d.%d" % (nip1_1, nip1_2, nip1_3, nip1_4)
                if device_ip == self._ip:
                    # 创建摄像头
                    self._camera = MvCamera()
                    ret = self._camera.MV_CC_CreateHandleWithoutLog(mvcc_dev_info)
                    if ret != 0:
                        self._logger.error("Create handle fail! ret[0x%x]" % ret)
                        return

                    # 打开摄像头
                    ret = self._camera.MV_CC_OpenDevice(MV_ACCESS_Exclusive, 0)
                    if ret != 0:
                        self._logger.error("Open device fail! ret[0x%x]" % ret)
                        return

                    self._camera.MV_CC_SetEnumValue('PixelFormat', 0x02180015)
                    # self._camera.MV_CC_SetEnumValue('GainAuto', 2)
                    # self._camera.MV_CC_SetFloatValue('ExposureTime', 40000.0000) # 40 ms
                    self._camera.MV_CC_SetFloatValue('ExposureTime', 20000.0000)  # 10 ms
                    self._camera.MV_CC_SetFloatValue('Gain', 0.0)
                    self._camera.MV_CC_SetFloatValue('AcquisitionFrameRate', 30.0)

                    self._camera.MV_CC_SetIntValue('Width', 1000)
                    self._camera.MV_CC_SetIntValue('Height', 1000)
                    self._camera.MV_CC_SetIntValue('OffsetX', 724)
                    self._camera.MV_CC_SetIntValue('OffsetY', 524)

                    # ch:注册抓图回调 | en:Register image callback
                    self._logger.info('Async mode: {0}'.format(self.async_mode))
                    if self.async_mode:
                        self._callback_fun = FrameInfoCallBack(self._recv_image_callback)
                        ret = self._camera.MV_CC_RegisterImageCallBackEx(self._callback_fun, ctypes.py_object(self))
                        if ret != 0:
                            self._logger.error("Register image callback fail! ret[0x%x]" % ret)

                    ret = self._camera.MV_CC_StartGrabbing()
                    if ret != 0:
                        self._logger.error("Grab image fail! ret[0x%x]" % ret)
                        return
                    self.device_init_done = True
                    self._logger.info('Init done')
                    break

    @staticmethod
    def _recv_image_callback(pData, pFrameInfo, pUser):
        user_obj = ctypes.cast(pUser, ctypes.py_object).value
        stFrameInfo = cast(pFrameInfo, POINTER(MV_FRAME_OUT_INFO_EX)).contents
        img_buff = None
        frame = None
        if stFrameInfo:
            # print("get one frame: Width[%d], Height[%d], nFrameNum[%d]" % (
            #     stFrameInfo.nWidth, stFrameInfo.nHeight, stFrameInfo.nFrameNum))
            # print("p type", stFrameInfo.enPixelType)  # 17301513
            if stFrameInfo.enPixelType == 35127316:  # RGB888
                img_buff = (c_ubyte * stFrameInfo.nWidth * stFrameInfo.nHeight * 3)()
                cdll.msvcrt.memcpy(byref(img_buff), pData, stFrameInfo.nWidth * stFrameInfo.nHeight * 3)
                data = np.frombuffer(img_buff, count=int(stFrameInfo.nWidth * stFrameInfo.nHeight * 3), dtype=np.uint8)
                data = data.reshape(stFrameInfo.nHeight, stFrameInfo.nWidth, 3)
                frame = cv2.cvtColor(data, cv2.COLOR_RGB2BGR)
                del img_buff
            elif stFrameInfo.enPixelType == 35127317:  # BGR888
                img_buff = (c_ubyte * stFrameInfo.nWidth * stFrameInfo.nHeight * 3)()
                cdll.msvcrt.memcpy(byref(img_buff), pData, stFrameInfo.nWidth * stFrameInfo.nHeight * 3)
                data = np.frombuffer(img_buff, count=int(stFrameInfo.nWidth * stFrameInfo.nHeight * 3), dtype=np.uint8)
                frame = data.reshape(stFrameInfo.nHeight, stFrameInfo.nWidth, 3)
                del img_buff

            # 将帧放入队列，如果队列已满，则替换最旧的帧
            if user_obj._frame_queue.full():
                user_obj._frame_queue.get_nowait()
            user_obj._frame_queue.put_nowait(frame)

    def _read_frames(self):
        try:
            stOutFrame = MV_FRAME_OUT()
            memset(byref(stOutFrame), 0, sizeof(stOutFrame))
            while self._running:
                ret = self._camera.MV_CC_GetImageBuffer(stOutFrame, 1000)
                if None != stOutFrame.pBufAddr and 0 == ret and stOutFrame.stFrameInfo.enPixelType == 35127316:
                    self._logger.info("Get rgb frame: Width[%d], Height[%d], nFrameNum[%d]" % (
                        stOutFrame.stFrameInfo.nWidth, stOutFrame.stFrameInfo.nHeight,
                        stOutFrame.stFrameInfo.nFrameNum))
                    pData = (c_ubyte * stOutFrame.stFrameInfo.nWidth * stOutFrame.stFrameInfo.nHeight * 3)()
                    cdll.msvcrt.memcpy(byref(pData), stOutFrame.pBufAddr,
                                       stOutFrame.stFrameInfo.nWidth * stOutFrame.stFrameInfo.nHeight * 3)
                    data = np.frombuffer(pData,
                                         count=int(stOutFrame.stFrameInfo.nWidth * stOutFrame.stFrameInfo.nHeight * 3),
                                         dtype=np.uint8)
                    data = data.reshape(stOutFrame.stFrameInfo.nHeight, stOutFrame.stFrameInfo.nWidth, -1)

                    frame = cv2.cvtColor(data, cv2.COLOR_RGB2BGR)

                    # 将帧放入队列，如果队列已满，则替换最旧的帧
                    if self._frame_queue.full():
                        self._frame_queue.get_nowait()
                    self._frame_queue.put_nowait(frame)

                    # image_control(data=data, stFrameInfo=stOutFrame.stFrameInfo)
                elif None != stOutFrame.pBufAddr and 0 == ret and stOutFrame.stFrameInfo.enPixelType == 35127317:
                    # self._logger.info("get bgr frame: Width[%d], Height[%d], nFrameNum[%d]" % (
                    #     stOutFrame.stFrameInfo.nWidth, stOutFrame.stFrameInfo.nHeight,
                    #     stOutFrame.stFrameInfo.nFrameNum))
                    pData = (c_ubyte * stOutFrame.stFrameInfo.nWidth * stOutFrame.stFrameInfo.nHeight * 3)()
                    cdll.msvcrt.memcpy(byref(pData), stOutFrame.pBufAddr,
                                       stOutFrame.stFrameInfo.nWidth * stOutFrame.stFrameInfo.nHeight * 3)
                    data = np.frombuffer(pData,
                                         count=int(stOutFrame.stFrameInfo.nWidth * stOutFrame.stFrameInfo.nHeight * 3),
                                         dtype=np.uint8)
                    frame = data.reshape(stOutFrame.stFrameInfo.nHeight, stOutFrame.stFrameInfo.nWidth, -1)

                    # 将帧放入队列，如果队列已满，则替换最旧的帧
                    if self._frame_queue.full():
                        self._frame_queue.get_nowait()
                    self._frame_queue.put_nowait(frame)
                else:
                    self._logger.info("No data[0x%x]" % ret)
                self._camera.MV_CC_FreeImageBuffer(stOutFrame)
        finally:
            pass
            # process.kill()

    def get_latest_frame(self):
        """获取最新一帧图像，如果队列为空则返回None"""
        try:
            return self._frame_queue.get_nowait()
        except Empty:
            return None


if __name__ == '__main__':
    camera = hikCamera('192.168.1.22', True)
    camera.start()
    kernal_size = 5

    try:
        while True:
            # time.sleep(1)
            frame = camera.get_latest_frame()
            if frame is None:
                time.sleep(0.05)
                continue
            last_frame = frame.copy()
            # print(frame)

            frame = cv2.GaussianBlur(frame, (kernal_size, kernal_size), 0)
            cv2.imshow("Camera", frame)

            key = cv2.waitKey(1)
            if key == ord('q'):
                break
            elif key == ord('s'):
                time_str = time.strftime('%H-%M-%S')
                print('saved', time_str, cv2.imwrite(f'./pics/hikSaved/{time_str}.jpg', last_frame))

    finally:
        camera.stop()
        cv2.destroyAllWindows()