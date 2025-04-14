from ultralytics.utils.benchmarks import benchmark
from ultralytics import YOLO

# model = YOLO('./weights/best-v3.pt')
# model.export(format='onnx', int8=True, data=r"F:\WireCore.v3i.yolov8\data.yaml")

model = YOLO('./weights/best-v3.torchscript')
model.val(data=r"F:\WireCore.v3i.yolov8\data.yaml")

# Benchmark on GPU
#benchmark(model='./weights/best-v3.pt', data=r"F:\WireCore.v3i.yolov8\data.yaml", imgsz=640, int8=True)