from ultralytics import YOLO
import cv2
import numpy as np

def get_gray_img_multichannel(img):
    gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    channels = img.shape[2]
    return np.repeat(gray_img[:, :, np.newaxis], channels, axis=2)

# model = YOLO("./weights/best-v3.pt", task="detect") # load the model
# r = model(r"F:\WireCore.v3i.yolov8\valid\images", save=True)
# img = cv2.imread(r"F:\WireDataSet\IMG_4740.jpeg")
# gray = get_gray_img_multichannel(img)
# s = model(gray, save=True)
# print(s)

# r = model(r"F:\WireCore.v1i.yolov8\train\images", save=True)

# model = YOLO("best-seg.pt", task="segement") # load the model
# r = model(r"F:\specialWire", save=True)
# print(r)

# ---------------------------------------------  segement test
# model = YOLO("./weights/wire_seg_v2_300epochs.pt", task="segement") # load the model
# model.export(format="openvino", int8=True, data=r"F:\Data Set\WireCore.v3i.yolov8\data.yaml")
#r = model(r"F:\Wire.v2i.yolov8\valid\images", save=True)

model = YOLO("../weights/best-v4.pt", task="detect") # load the model
r = model(r"C:\Users\Lenovo\MVS\Data", save=True)
# model.export(format="engine", half=True)

#model.export(format="openvino", int8=True, data=r"F:\Data Set\WireCore.v3i.yolov8\data.yaml")
