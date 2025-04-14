import cv2
import numpy as np

def read_points_from_file(file_path):
    with open(file_path, 'r') as file:
        points = []
        for line in file:
            parts = line.strip().split()
            if len(parts) > 1:  # 确保至少有一个点
                points.append([float(x) for x in parts[1:]])
        return points

def draw_points_on_image(image_path, points):
    # 读取图像
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError("图像文件无法读取或文件路径错误。")
    cv2.namedWindow('Image with Points', cv2.WINDOW_GUI_NORMAL)
    # 绘制点
    for point in points:
        for x, y in zip(point[::2], point[1::2]):
            # 将点的坐标乘以图像的长宽
            x_scaled = int(x * image.shape[1])
            y_scaled = int(y * image.shape[0])
            cv2.circle(image, (x_scaled, y_scaled), 5, (0, 255, 0), -1)  # 绘制绿色的点

            # cv2.imshow('Image with Points', image)
            # cv2.waitKey(0)

    # 显示图像
    cv2.namedWindow('Image with Points', cv2.WINDOW_GUI_NORMAL)
    cv2.imshow('Image with Points', image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

def main():
    # 图像文件路径
    # image_path = r"F:\ss.jpg"
    # # 文本文件路径
    # text_file_path = r"F:\ss.txt"
    image_path = r"F:\WireDataSet\IMG_5076.JPG"
    text_file_path = r"F:\WireDataSet\IMG_5076.txt"


    # 读取文本文件中的点
    points = read_points_from_file(text_file_path)
    print(points)

    # 绘制点到图像上
    draw_points_on_image(image_path, points)

if __name__ == '__main__':
    main()