import cv2
import numpy as np

import imageProc,rtspCamera
import hikCamera
class Machine:

    def __init__(self):
        self.imageProcess = imageProc.ImageProc()
        #self.camera1 = rtspCamera.Camera('rtsp://admin:wa123456@192.168.1.21:554/Streaming/Channels/101')
        self.camera2 = hikCamera.hikCamera('192.168.1.22')

        self.imageProcess.load_model()
        self.imageProcess.plot_color = (255, 255, 0)

        self.camera2.start()


    def test_detect_on_hikcam(self):
        try:
            while True:
                frame = self.camera2.get_latest_frame()
                if frame is not None:
                    frame = self.imageProcess.gaussian_blur(frame, 3)

                    # 获取图像的宽度和高度
                    height, width = frame.shape[:2]

                    # 计算ROI的起始点坐标
                    start_x = max(0, int((width - 1000) / 2))
                    start_y = max(0, int((height - 1000) / 2))

                    # 提取1000x1000的中心区域作为ROI
                    roi = frame[start_y:start_y + 1000, start_x:start_x + 1000]

                    # 对ROI进行后续处理
                    has_dispersed_wire, result_img = self.imageProcess.detect_dispersed_wire(roi)

                    if has_dispersed_wire:
                        result_img = self.imageProcess.add_chinese_text(result_img,
                                                                        f'识别到线芯散股', (0, 10))
                    else:
                        result_img = self.imageProcess.add_chinese_text(result_img,
                                                                        f'未识别到线芯散股', (0, 10))


                    # 显示处理后的图像
                    cv2.imshow("Wire detect result", result_img)

                    # 按'q'键退出循环
                if cv2.waitKey(1) == ord('q'):
                    break
        finally:
            self.camera2.stop()
            cv2.destroyAllWindows()

    def test_segment_on_hikcam(self):
        try:
            while True:
                frame = self.camera2.get_latest_frame()
                if frame is not None:
                    frame = self.imageProcess.gaussian_blur(frame, 3)

                    # 获取图像的宽度和高度
                    height, width = frame.shape[:2]

                    # 计算ROI的起始点坐标
                    start_x = max(0, int((width - 1000) / 2))
                    start_y = max(0, int((height - 1000) / 2))

                    # 提取1000x1000的中心区域作为ROI
                    roi = frame[start_y:start_y + 1000, start_x:start_x + 1000]

                    # 对ROI进行后续处理
                    center_and_angle, result_img = self.imageProcess.seg_wire(roi)

                    # 识别结果大于1
                    if len(center_and_angle) > 0:
                        print(center_and_angle)
                        c = center_and_angle[0]
                        mid = 500
                        scale = 0.0056
                        x = c[0]
                        y = c[1]
                        angle = c[2]

                        if x < 500:
                            result_img = self.imageProcess.add_chinese_text(result_img, f'向左移动{(500 - x) * scale:.5f}cm', (0, 10))
                        else:
                            result_img = self.imageProcess.add_chinese_text(result_img, f'向右移动{(x - 500) * scale:.5f}cm', (0, 10))

                        if angle < 90:
                            result_img = self.imageProcess.add_chinese_text(result_img,
                                                                            f'机械爪向右旋转{(90 - angle):.5f}度', (0, 40))
                        else:
                            result_img = self.imageProcess.add_chinese_text(result_img,
                                                                            f'机械爪向左旋转{(angle - 90):.5f}度', (0, 40))
                    else:
                        result_img = self.imageProcess.add_chinese_text(result_img,
                                                                        f'未识别到线缆', (0, 10))

                    # has_dispersed_wire, result_img = self.imageProcess.detect_dispersed_wire(roi)

                    # 显示处理后的图像
                    cv2.imshow("Wire seg result", result_img)

                    # 按'q'键退出循环
                if cv2.waitKey(1) == ord('q'):
                    break
        finally:
            self.camera2.stop()
            cv2.destroyAllWindows()

    def test_seg_and_detect_on_hikcam(self):
        try:
            while True:
                frame = self.camera2.get_latest_frame()
                if frame is not None:
                    frame = self.imageProcess.gaussian_blur(frame, 3)

                    # 获取图像的宽度和高度
                    height, width = frame.shape[:2]

                    # 计算ROI的起始点坐标
                    start_x = max(0, int((width - 1000) / 2))
                    start_y = max(0, int((height - 1000) / 2))

                    # 提取1000x1000的中心区域作为ROI
                    roi = frame[start_y:start_y + 1000, start_x:start_x + 1000]

                    half_height = roi.shape[0] // 2

                    bottom_half = roi[:half_height, :]
                    top_half = roi[half_height:, :]

                    # 对ROI进行后续处理
                    center_and_angle, top_half_res = self.imageProcess.seg_wire(top_half)
                    center_and_class, btm_half_res = self.imageProcess.detect_wire(bottom_half)

                    result_image = cv2.vconcat([btm_half_res, top_half_res])

                    # 识别结果大于1
                    if len(center_and_angle) > 0:
                        print(center_and_angle)
                        c = center_and_angle[0]
                        mid = 500
                        scale = 0.0056
                        x = int(c[0])
                        y = int(c[1])
                        angle = c[2]

                        if x < 450:
                            result_image = self.imageProcess.add_chinese_text(result_image, f'向左移动{(500 - x) * scale:.5f}cm', (0, 10))
                            result_image = self.imageProcess.add_chinese_text(result_image,'→',(x, y + 500), (255, 0, 255), 120)
                        elif x > 550:
                            result_image = self.imageProcess.add_chinese_text(result_image, f'向右移动{(x - 500) * scale:.5f}cm', (0, 10))
                            result_image = self.imageProcess.add_chinese_text(result_image, '←', (x - 100, y + 500), (255, 0, 255), 120)
                        else:
                            result_image = self.imageProcess.add_chinese_text(result_image,
                                                                              f'位置合适，可以插入端子',
                                                                              (0, 10))
                            result_image = self.imageProcess.add_chinese_text(result_image, '↑', (x - 20, y + 500),
                                                                              (255, 0, 255), 120)

                        if angle < 90:
                            result_image = self.imageProcess.add_chinese_text(result_image,
                                                                            f'机械爪向右旋转{(90 - angle):.5f}度', (0, 40))
                        else:
                            result_image = self.imageProcess.add_chinese_text(result_image,
                                                                            f'机械爪向左旋转{(angle - 90):.5f}度', (0, 40))
                    else:
                        result_image = self.imageProcess.add_chinese_text(result_image,
                                                                        f'未识别到线缆', (0, 10))

                    has_dispersed_wire = False
                    for wire_res in center_and_class:
                        if wire_res[2] == 1:
                            has_dispersed_wire = True

                    if has_dispersed_wire:
                        result_image = self.imageProcess.add_chinese_text(result_image,
                                                                        f'识别到线芯散股', (0, 70))
                    else:
                        result_image = self.imageProcess.add_chinese_text(result_image,
                                                                        f'未识别到线芯散股', (0, 70))

                    # has_dispersed_wire, result_img = self.imageProcess.detect_dispersed_wire(roi)

                    # 显示处理后的图像
                    cv2.imshow("Wire seg result", result_image)

                    # 按'q'键退出循环
                if cv2.waitKey(1) == ord('q'):
                    break
        finally:
            self.camera2.stop()
            cv2.destroyAllWindows()

    def test_seg_and_dct(self):
        try:
            pos_fit = False
            while True:
                frame = self.camera2.get_latest_frame()
                if frame is not None:
                    frame = self.imageProcess.gaussian_blur(frame, 3)

                    # 获取图像的宽度和高度
                    height, width = frame.shape[:2]

                    # 计算ROI的起始点坐标
                    start_x = max(0, int((width - 1000) / 2))
                    start_y = max(0, int((height - 1000) / 2))

                    # 提取1000x1000的中心区域作为ROI
                    roi = frame[start_y:start_y + 1000, start_x:start_x + 1000]

                    half_height = roi.shape[0] // 2

                    bottom_half = roi[:half_height, :]
                    top_half = roi[half_height:, :]

                    # 对ROI进行后续处理
                    center_and_angle, top_half_res = self.imageProcess.seg_wire(top_half)
                    center_and_class, btm_half_res = self.imageProcess.detect_wire(bottom_half)

                    print(center_and_class)

                    result_image = cv2.vconcat([btm_half_res, top_half_res])

                    if not pos_fit and len(center_and_angle) > 0:
                        c = center_and_angle[0]
                        mid = 500
                        scale = 0.0056
                        x = int(c[0])
                        y = int(c[1])
                        angle = c[2]

                        if angle < 90:
                            result_image = self.imageProcess.add_chinese_text(result_image,
                                                                            f'机械爪向右旋转{(90 - angle):.5f}度', (0, 40))
                        else:
                            result_image = self.imageProcess.add_chinese_text(result_image,
                                                                            f'机械爪向左旋转{(angle - 90):.5f}度', (0, 40))

                        if x < 450:
                            result_image = self.imageProcess.add_chinese_text(result_image, f'向左移动{(500 - x) * scale:.5f}cm', (0, 10))
                            result_image = self.imageProcess.add_chinese_text(result_image,'←',(x, y + 500), (255, 0, 255))
                        elif x > 550:
                            result_image = self.imageProcess.add_chinese_text(result_image, f'向右移动{(x - 500) * scale:.5f}cm', (0, 10))
                            result_image = self.imageProcess.add_chinese_text(result_image, '→', (x, y + 500), (255, 0, 255))
                        else:
                            result_image = self.imageProcess.add_chinese_text(result_image,
                                                                              f'位置合适，可以插入端子',
                                                                              (0, 10))
                            pos_fit = True

                    elif pos_fit and len(center_and_angle) > 0:
                        c = center_and_angle[0]
                        x = int(c[0])
                        y = int(c[1])
                        result_image = self.imageProcess.add_chinese_text(result_image, '↑', (x, y + 500),
                                                                          (255, 0, 255))
                    elif len(center_and_angle) == 0:
                        result_image = self.imageProcess.add_chinese_text(result_image,
                                                                        '未识别到线缆', (0, 10))

                    has_dispersed_wire = False
                    for wire_res in center_and_class:
                        if wire_res[2] == 1:
                            has_dispersed_wire = True

                    if has_dispersed_wire and pos_fit:
                        result_image = self.imageProcess.add_chinese_text(result_image,
                                                                        f'识别到线芯散股', (0, 70))
                    elif pos_fit:
                        result_image = self.imageProcess.add_chinese_text(result_image,
                                                                        f'未识别到线芯散股', (0, 70))

                    # has_dispersed_wire, result_img = self.imageProcess.detect_dispersed_wire(roi)

                    # 显示处理后的图像
                    cv2.imshow("Wire seg result", result_image)

                    # 按'q'键退出循环
                if cv2.waitKey(1) == ord('q'):
                    break
        finally:
            self.camera2.stop()
            cv2.destroyAllWindows()

if __name__ == '__main__':
    m = Machine()

    # m.test_seg_and_dct()
    m.test_seg_and_detect_on_hikcam()
    # m.test_segment_on_hikcam()
    # m.test_detect_on_hikcam()
