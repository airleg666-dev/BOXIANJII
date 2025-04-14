from timeit import timeit
import cv2
import numpy as np
import torch
from ultralytics import YOLO
import logging
import os
import math

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


class ImageProc:

    def __init__(self):
        self._wire_dispersed_detect_path = './weights/best-v4.pt'
        # self._wire_dispersed_detect_path = './weights/wire_core_int8_openvino_model'  # cpu inference 400 - 500 ms
        # self._wire_dispersed_detect_path = './weights/best-v3.engine'
        self._wire_seg_path = './weights/wire_seg_v2_300epochs.pt'  # cpu inference 1500 ms, 4060Ti inference 40 - 50 ms
        # self._wire_seg_path = './weights/wire_seg_v2_300epochs_int8_openvino_model'  # cpu inference 500 - 800 ms
        self.plot_color = (255, 255, 255)
        self.logger = logging.getLogger('Image Proc Module')
        self.logger.info('Inited')

    def load_model(self):
        self._wire_dispersed_detect_model = YOLO(self._wire_dispersed_detect_path, task="detect")
        self._wire_seg_model = YOLO(self._wire_seg_path, task="segment", verbose=False)
        if torch.cuda.is_available():
            self._wire_dispersed_detect_model.to(torch.device('cuda:0'))
            self._wire_seg_model.to(torch.device('cuda:0'))
            self.logger.info('Using device: cuda:0')
        #self._wire_seg_model.compile()
        self.logger.info('Load All Weights Done')

    # 检测线芯散股
    def detect_dispersed_wire(self, img):
        if not isinstance(img, np.ndarray) or self._wire_dispersed_detect_model is None:
            self.logger.error('Invalid Image')
            return None, None

        result = self._wire_dispersed_detect_model(img, imgsz=640, iou=0.2, verbose=True)[0]
        result = result.cpu()
        result_img = img.copy()
        clss = np.array(result.boxes.cls, dtype=np.int32)
        xyxys = np.array(result.boxes.xyxy, dtype=np.int32)
        # print(clss, xyxys)
        has_dispersed_wire = 1 in clss
        for cls, xyxy in zip(clss, xyxys):
            # cv2.putText(result_img, result.names[cls], (xyxy[0] + 20, xyxy[1] - 20), cv2.FONT_HERSHEY_SIMPLEX, 1,
            #             self.plot_color, 2)
            cv2.rectangle(result_img, (xyxy[0], xyxy[1]), (xyxy[2], xyxy[3]), self.plot_color, 2)

        return has_dispersed_wire, result_img

    def detect_wire(self, img, plot=True):
        if not isinstance(img, np.ndarray) or self._wire_dispersed_detect_model is None:
            self.logger.error('Invalid Image')
            return None, None

        result = self._wire_dispersed_detect_model(img, imgsz=640, iou=0.2, verbose=True)[0]
        result = result.cpu()

        if plot:
            result_img = result.plot()  # 使用官方绘制方法
        else:
            result_img = img.copy()

        clss = np.array(result.boxes.cls, dtype=np.int32)
        xyxys = np.array(result.boxes.xyxy, dtype=np.int32)

        center_and_class = []
        for cls, xyxy in zip(clss, xyxys):
            center = (int((xyxy[0] + xyxy[2]) / 2), int((xyxy[1] + xyxy[3]) / 2))

            if plot:  # 自定义绘制方法 绘制中心点以及坐标文本
                # cv2.putText(result_img, result.names[cls], (xyxy[0] + 20, xyxy[1] - 20), cv2.FONT_HERSHEY_SIMPLEX, 1,
                #             self.plot_color, 2)
                # cv2.rectangle(result_img, (xyxy[0], xyxy[1]), (xyxy[2], xyxy[3]), self.plot_color, 2)

                cv2.circle(result_img, center, 4, self.plot_color, -1)
                cv2.putText(result_img, f'C:({int(center[0])},{int(center[1])})',
                            (int(center[0] + 20), int(center[1] - 20)), cv2.FONT_HERSHEY_SIMPLEX, 1, self.plot_color, 2)

            center_and_class.append((center[0], center[1], cls))

        return center_and_class, result_img

    # 分割线芯，获取抓取位置
    def seg_wire(self, img, percentage=0.1, plot=True):
        if not isinstance(img, np.ndarray) or self._wire_seg_model is None:
            self.logger.error('Invalid Image')
            return None, None

        result = self._wire_seg_model(img, imgsz=640, iou=0.3, verbose=True)[0]
        mask = result.masks
        if mask is None:
            self.logger.warning('No Wire Detected')
            return [], img.copy()

        # show_img = np.zeros(mask.orig_shape, dtype=np.uint8)
        percentages = [max(0.01, percentage - 0.1), min(0.99, percentage + 0.1)]
        result_img = img.copy()
        center_with_angle = []
        if isinstance(mask.xy, list):
            xys = mask.xy
        else:
            xys = [mask.xy]

        for xy in xys:
            lc = []
            temp_img = np.zeros(mask.orig_shape)
            points = np.array(xy, dtype=np.int32).reshape((-1, 1, 2))
            cv2.polylines(temp_img, [points], isClosed=True, color=(255), thickness=2)
            cv2.polylines(result_img, [points], isClosed=True, color=self.plot_color, thickness=2)

            # max_x = np.amax(points[..., 0])
            # min_x = np.amin(points[..., 0])
            try:
                max_y = np.amax(points[..., 1])
                min_y = np.amin(points[..., 1])
            except Exception as e:
                continue

            for p in percentages:
                catch_center_y = int(min_y + (max_y - min_y) * p)
                max_pixels = temp_img[catch_center_y] == 255
                x_loc = np.where(max_pixels)[0]
                catch_center_x = int(np.mean(x_loc))
                center = (catch_center_x, catch_center_y)
                lc.append(center)

            angle = np.arctan((lc[1][1] - lc[0][1]) / -(lc[1][0] - lc[0][0] + 0.0001)) / np.pi * 180
            if angle < 0:
                angle += 180
            center = (int((lc[0][0] + lc[1][0]) / 2), int((lc[0][1] + lc[1][1]) / 2))
            center_with_angle.append((center[0], center[1], angle))

            if plot:
                cv2.circle(result_img, center, 4, self.plot_color, -1)
                cv2.line(result_img, lc[0], lc[1], self.plot_color, 2)
                cv2.putText(result_img, f'L:({int(center[0])},{int(center[1])}) A:{angle:.2F}',
                            (int(center[0] + 20), int(center[1] - 20)), cv2.FONT_HERSHEY_SIMPLEX, 1, self.plot_color, 2)

        if len(center_with_angle) == 0:
            self.logger.warning('No Wire Detected')

        return center_with_angle, result_img

    def detect_hc(self, img):
        if not isinstance(img, np.ndarray):
            self.logger.error('Invalid Image')
            return False, None

        area_threshold = 2000
        aspect_ratio_min = 0.8
        aspect_ratio_max = 1.2

        aspect_ratio_min = 0.6
        aspect_ratio_max = 1.4

        # img = cv2.GaussianBlur(img, (7, 7), 0)
        img = cv2.GaussianBlur(img, (5, 5), 0)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        result_img = img.copy()

        edges = cv2.Canny(gray, 75, 200)
        contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

        ellipses = []
        for contour in contours:
            # step 1, 校验轮廓长度
            if len(contour) < 30:
                continue

            # step 2, 校验长宽长度
            x, y, w, h = cv2.boundingRect(contour)
            contour_area = w * h
            aspect_ratio = w / h if h != 0 else 0

            if aspect_ratio_max < aspect_ratio or aspect_ratio < aspect_ratio_min or contour_area < area_threshold:
                continue

            # step 3, 校验RANSAC匹配是否成功
            ellipse, rate = ImageProc.ransac_fit_ellipse(contour, 10, 20, 0.06)

            if rate < 0.8:
                continue

            # step 3, 校验匹配是否成功
            # ellipse = cv2.fitEllipse(contour)
            # if None in ellipse:
            #     continue

            # step 4, 校验椭圆A，B
            axes = ellipse[1]

            major_axis = axes[0] / 2.0
            minor_axis = axes[1] / 2.0
            rate = major_axis / minor_axis

            if aspect_ratio_max < rate or rate < aspect_ratio_min:
                continue

            # step 5, 校验匹配像素数量
            # temp_img = np.zeros_like(edges)
            # cv2.ellipse(temp_img, ellipse, (255), 2)
            # mask_and = cv2.bitwise_and(edges, temp_img)
            # mask_and_white_cnt = len(np.where(mask_and == 255)[0])

            # roi = edges[y: y + h, x: x + w]
            # roi_white_cnt = len(np.where(roi == 255)[0])
            # #plt_show_img(roi, 'gray')

            # if mask_and_white_cnt / roi_white_cnt < 0.6:
            #     continue

            # step 6, 校验是否重叠
            min_d = 9999999999
            for e in ellipses:
                d = ((e[0][0] - ellipse[0][0]) ** 2 + (e[0][1] - ellipse[0][1]) ** 2) ** 0.5
                min_d = min(min_d, d)
            if min_d < 20:
                continue

            ellipses.append(ellipse)

        centers = []
        for ellipse in ellipses:
            center = ellipse[0]
            centers.append((int(center[0]), int(center[1])))
            cv2.ellipse(result_img, ellipse, (255, 255, 255), 4)
            cv2.circle(result_img, (int(center[0]), int(center[1])), 4, (255, 255, 255), -1)
            cv2.putText(result_img, f'({int(center[0])},{int(center[1])})',
                        (int(center[0] + 20), int(center[1] - 20)), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        return centers, result_img

    @staticmethod
    def add_chinese_text(img, text, position, textColor=(0, 255, 0), textSize=30):
        from PIL import Image, ImageDraw, ImageFont
        if (isinstance(img, np.ndarray)):
            img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(img)
        fontStyle = ImageFont.truetype("msyh.ttf", textSize, encoding="utf-8")
        b, g, r = textColor
        textColor = (r, g, b)
        draw.text(position, text, textColor, font=fontStyle)

        return cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)

    @staticmethod
    def ransac_fit_ellipse(contour, sample_cnt=15, times=20, tolerance=0.06):
        n = len(contour)
        best_fit = None
        best_cnt = 0

        for i in range(times):
            # 随机选择cnt个点
            sample_idxs = np.random.choice(n, sample_cnt, replace=False)
            sample_points = contour[sample_idxs]

            ellipse = cv2.fitEllipse(sample_points)
            if None in ellipse:
                continue

            h, k = ellipse[0]
            a, b = ellipse[1]
            a2 = (a / 2) ** 2
            b2 = (b / 2) ** 2

            theta = ellipse[2] / np.pi
            cos_theta = np.cos(-theta)
            sin_theta = np.sin(-theta)

            fit_cnt = 0
            for p in contour:
                x, y = p[0]
                x_prime = x - h
                y_prime = y - k

                x_rotated = x_prime * cos_theta - y_prime * sin_theta
                y_rotated = x_prime * sin_theta + y_prime * cos_theta

                distance = (x_rotated ** 2 / a2 + y_rotated ** 2 / b2) - 1
                if abs(distance) < tolerance:
                    fit_cnt += 1

            if fit_cnt > best_cnt:
                best_fit = ellipse
                best_cnt = fit_cnt

            if best_cnt / n >= 0.95:
                break

        return best_fit, best_cnt / n

    @staticmethod
    def im_read(img_path):
        return cv2.imread(img_path)

    @staticmethod
    def im_write(img_path, img):
        cv2.imwrite(img_path, img)

    @staticmethod
    def gaussian_blur(img, kernal_size=3):
        if kernal_size % 2 == 0:
            kernal_size = kernal_size + 1
        return cv2.GaussianBlur(img, (kernal_size, kernal_size), 0)

    @staticmethod
    def canny(img):
        cv2.Canny(img, 75, 200)


def location_map(location, center, orig_size, distance, theta):
    x = (orig_size[0] ** 2 + orig_size[1] ** 2) ** 0.5 * 0.5
    rate = x / distance / math.tan(theta / math.pi)

    return location


if __name__ == '__main__':
    imgPorc = ImageProc()
    imgPorc.load_model()

    img_path = r"F:\wire-seg\IMG_5478.JPG"
    img_path = './pics/IMG_20240807_160104.jpg'
    img_path = r"F:\Data Set\wire_core_2\IMG_5664.JPG"
    # img_path = './pics/IMG_20240815_143027.jpg'

    img = cv2.imread(img_path)

    # has, r_img = imgPorc.detect_dispersed_wire(img)
    # print(has)

    # --------------------------------------------------

    # centers, r_img = imgPorc.detect_hc(img)
    # imgPorc.im_write('./pics/hc-detect.jpg', r_img)
    # --------------------------------------------------

    ret, res = imgPorc.seg_wire(img)
    print(ret)
    imgPorc.im_write('./pics/seg-wire.jpg', res)
    cv2.imshow('seg wire', res)
    cv2.waitKey(0)
