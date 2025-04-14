import cv2
import numpy as np

# 创建窗口
cv2.namedWindow('Original Image', cv2.WINDOW_GUI_NORMAL)
cv2.namedWindow('Thresholded Image')

# 创建跟踪条，用于调整HSV的H, S, V阈值
h_min = 170
s_min = 70
v_min = 125
h_max = 180
s_max = 255
v_max = 255

# 设置跟踪条的回调函数
def nothing(x):
    pass

# 创建跟踪条
cv2.createTrackbar('H Min', 'Original Image', h_min, 179, nothing)
cv2.createTrackbar('S Min', 'Original Image', s_min, 255, nothing)
cv2.createTrackbar('V Min', 'Original Image', v_min, 255, nothing)
cv2.createTrackbar('H Max', 'Original Image', h_max, 179, nothing)
cv2.createTrackbar('S Max', 'Original Image', s_max, 255, nothing)
cv2.createTrackbar('V Max', 'Original Image', v_max, 255, nothing)

# 读取图片
image = cv2.imread(r"F:\WireDataSet\IMG_4741.jpeg")  # 替换为你的图片路径
image = cv2.medianBlur(image, 5)
#image = cv2.GaussianBlur(image, (5, 5), 0.5)
image = cv2.resize(image, dsize=(512, 512))
hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

# 显示图片的函数
def display_images():
    global h_min, s_min, v_min, h_max, s_max, v_max, hsv

    # 从跟踪条获取HSV阈值
    h_min = cv2.getTrackbarPos('H Min', 'Original Image')
    s_min = cv2.getTrackbarPos('S Min', 'Original Image')
    v_min = cv2.getTrackbarPos('V Min', 'Original Image')
    h_max = cv2.getTrackbarPos('H Max', 'Original Image')
    s_max = cv2.getTrackbarPos('S Max', 'Original Image')
    v_max = cv2.getTrackbarPos('V Max', 'Original Image')

    # 根据阈值二值化图片
    lower = np.array([h_min, s_min, v_min])
    upper = np.array([h_max, s_max, v_max])
    mask = cv2.inRange(hsv, lower, upper)
    result = cv2.bitwise_and(image, image, mask=mask)
    s = np.hstack((image,result))

    # 显示图片
    cv2.imshow('Original Image', image)
    cv2.imshow('Thresholded Image', result)

    # 等待按键，如果按下'q'则退出
    if cv2.waitKey(20) & 0xFF == ord('q'):
        cv2.destroyAllWindows()

# 初始显示
display_images()

# 跟踪条的回调函数，当滑块移动时更新显示
def on_trackbar(val):
    display_images()

# # 为每个跟踪条设置回调函数
# cv2.setTrackbarCallback('H Min', on_trackbar)
# cv2.setTrackbarCallback('S Min', on_trackbar)
# cv2.setTrackbarCallback('V Min', on_trackbar)
# cv2.setTrackbarCallback('H Max', on_trackbar)
# cv2.setTrackbarCallback('S Max', on_trackbar)
# cv2.setTrackbarCallback('V Max', on_trackbar)

# 主循环，等待用户操作
while True:
    display_images()