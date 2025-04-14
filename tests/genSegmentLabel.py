import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
from matplotlib import pyplot as plt


class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y


def plt_show_img(img):
    plt.imshow(img)
    plt.axis('off')  # 不显示坐标轴
    plt.show()


def polygon_to_points(polygon):
    points = []
    for p in polygon:
        # print(p)
        points.append(Point(p[0][0], p[0][1]))
    # points = polygon[0].tolist()
    # points = [Point(x, y) for x, y in polygon]
    return points


def points_to_polygon(points):
    temp_list = []
    for p in points:
        temp_list.append([[p.x, p.y]])

    # points_array = np.array(points, dtype=np.int32)
    points_array = np.array(temp_list, dtype=np.int32)
    # polygon = [points_array]
    return points_array


def concave_to_convex(point_list):
    point_list_clone = point_list

    # Correct polygon direction to counter-clockwise
    correct_polygon_direction(point_list_clone)

    j = 0
    while j < len(point_list_clone):
        i = (j - 1 + len(point_list_clone)) % len(point_list_clone)
        k = (j + 1) % len(point_list_clone)
        x1 = point_list_clone[j].x - point_list_clone[i].x
        y1 = point_list_clone[j].y - point_list_clone[i].y
        x2 = point_list_clone[k].x - point_list_clone[i].x
        y2 = point_list_clone[k].y - point_list_clone[i].y
        cross_product = x1 * y2 - x2 * y1

        if cross_product > 0:
            # Convex vertex
            j += 1
        else:
            # Concave vertex or collinear
            del point_list_clone[j]
            if j == len(point_list_clone):
                j = 0
            elif j > 0:
                j -= 1

    return point_list_clone


def correct_polygon_direction(point_list):
    if not point_list:
        return

    # Find the index of the highest point
    highest_point_index = -1
    highest_y = -999999999
    for i, point in enumerate(point_list):
        if point.y > highest_y:
            highest_y = point.y
            highest_point_index = i

    # Determine the direction of the polygon
    last_point = point_list[(highest_point_index - 1 + len(point_list)) % len(point_list)]
    cur_point = point_list[highest_point_index]
    next_point = point_list[(highest_point_index + 1) % len(point_list)]
    x1 = cur_point.x - last_point.x
    y1 = cur_point.y - last_point.y
    x2 = next_point.x - last_point.x
    y2 = next_point.y - last_point.y

    cross_product = x1 * y2 - x2 * y1
    direction = -1 if cross_product > 0 else 1

    # Reverse the list if clockwise
    if direction == 1:
        point_list.reverse()


def get_polygons(grayscale_image):
    # 确保输入是二维数组
    if len(grayscale_image.shape) != 2:
        raise ValueError("输入图像必须是灰度图像")

    # 将灰度图像转换为二值图像
    _, binary_image = cv2.threshold(grayscale_image, 127, 255, cv2.THRESH_BINARY)

    # 查找轮廓
    contours, _ = cv2.findContours(binary_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contours:
        largest_contour = max(contours, key=cv2.contourArea)

        epsilon = 0.001 * cv2.arcLength(largest_contour, True)
        approx_polygon = cv2.approxPolyDP(largest_contour, epsilon, True)
        # print(type(approx_polygon), approx_polygon.shape)

        points = polygon_to_points(approx_polygon)

        convex_points = concave_to_convex(points)
        convex_points = concave_to_convex(convex_points)
        # convex_points = concave_to_convex(convex_points)

        convex_polygon = points_to_polygon(convex_points)
        return approx_polygon, convex_polygon
    return None, None


def process_image_threshold(image, channel, lower_threshold, upper_threshold):
    channel_value = image[:, :, channel]

    # 创建掩模
    _, mask = cv2.threshold(channel_value, lower_threshold, upper_threshold, cv2.THRESH_BINARY)

    kernel = np.ones((8, 8), np.uint8)
    erosion = cv2.erode(mask, kernel, iterations=5)
    dilation = cv2.dilate(erosion, kernel, iterations=7)

    masked_image = cv2.bitwise_and(image, image, mask=dilation)
    result_image = cv2.subtract(image, masked_image)

    return result_image

def gen_label(img, color):
    if color == 'red':
        h_min = 0
        s_min = 70
        v_min = 125
        h_max = 20
        s_max = 255
        v_max = 255
    elif color == 'yellow':
        h_min = 20
        s_min = 90
        v_min = 140
        h_max = 35
        s_max = 255
        v_max = 255
    elif color == 'blue':
        h_min = 100
        s_min = 100
        v_min = 100
        h_max = 120
        s_max = 255
        v_max = 255
    elif color == 'green':
        h_min = 80
        s_min = 65
        v_min = 160
        h_max = 95
        s_max = 255
        v_max = 255


    lower = np.array([h_min, s_min, v_min])
    upper = np.array([h_max, s_max, v_max])
    new_mask = cv2.inRange(img, lower, upper)
    if color == 'red':
        h_min = 170
        s_min = 50
        v_min = 120
        h_max = 180
        s_max = 255
        v_max = 255
        lower = np.array([h_min, s_min, v_min])
        upper = np.array([h_max, s_max, v_max])
        new_mask_2 = cv2.inRange(img, lower, upper)
        new_mask = cv2.bitwise_or(new_mask, new_mask_2)
        kernel = np.ones((3, 3), np.uint8)
        erosion = cv2.erode(new_mask, kernel, iterations=5)
        new_mask = cv2.dilate(erosion, kernel, iterations=5)
        # cv2.namedWindow('1', cv2.WINDOW_GUI_NORMAL)
        # cv2.imshow("1", new_mask)
        # cv2.waitKey(0)

    shape = new_mask.shape

    contours, _ = cv2.findContours(new_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    # largest_contour = max(contours, key=cv2.contourArea)
    approx_polygon, convex_polygon = get_polygons(new_mask)
    if approx_polygon is None or len(approx_polygon) < 5:
        return ''

    label = '0'
    for p in approx_polygon:
        label += f' {p[0][0] / shape[1]:.4} {p[0][1] / shape[0]:.4}'
        # label += f' {p[0][0]/ shape[1]} {p[0][1] / shape[0]}'
    label += '\n'
    return label


root_dir = r'F:\WireDataSet'
all_files = os.listdir(root_dir)
image_files = []
txt_files = []
for f in all_files:
    if f.find('.jpg') != -1:
        image_files.append(f)
        txt_files.append(f.replace('jpg', 'txt'))
    if f.find('.JPG') != -1:
        image_files.append(f)
        txt_files.append(f.replace('JPG', 'txt'))
    if f.find('.jpeg') != -1:
        image_files.append(f)
        txt_files.append(f.replace('jpeg', 'txt'))
# print(image_files)
# print(txt_files)
# image_files = [r"IMG_4741.jpeg"]
# txt_files = [r"IMG_4741.txt"]
for img_name,txt in zip(image_files, txt_files):
    img = cv2.imread(root_dir + '/' + img_name)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    label = gen_label(hsv, 'red')
    # label += gen_label(hsv, 'yellow')
    # label += gen_label(hsv, 'blue')
    # label += gen_label(hsv, 'green')

    print(txt ,label)
    with open(root_dir + '/' + txt, 'w+') as f:
        f.write(label)


#image_file = r"F:\WireDataSet\IMG_4747.jpeg"

# with open(label_file, 'w+') as f:
#     f.write(label)