from ultralytics import YOLO
import torch

if __name__ == '__main__':
    model = YOLO('../weights/best-v3.pt', task='detect')
    yaml_p = r"D:\Python Projects\wire-detect\pics\WireCore.v4i.yolov8\data.yaml"

    results = model.train(data=yaml_p, epochs=200, batch=6, imgsz=640, device=torch.device("cuda:0"))

