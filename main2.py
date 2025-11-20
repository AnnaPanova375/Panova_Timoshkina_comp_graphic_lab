import numpy as np
from PIL import Image, ImageOps
import math

img_mat = np.zeros((1000, 1000, 3), dtype=np.uint8)
z_buffer = [[math.inf for _ in range(1000)] for _ in range(1000)]
def baricentric(x0,x1,x2,y0,y1,y2,x,y):
    denominator = ((x0 - x2) * (y1 - y2) - (x1 - x2) * (y0 - y2))

    if abs(denominator) < 1e-10:
        return 0.33, 0.33, 0.33
    lambda0 = ((x-x2)*(y1-y2)-(x1-x2)*(y-y2))/((x0-x2)*(y1-y2)-(x1-x2)*(y0-y2))
    lambda1 = ((x0-x2)*(y-y2)-(x-x2)*(y0-y2))/((x0-x2)*(y1-y2)- (x1-x2)*(y0-y2))
    lambda2 = 1.0 - lambda0 - lambda1
    return lambda0,lambda1,lambda2
def triangle(x0,x1,x2,y0,y1,y2,img,color, z0,z1,z2):
    xmin = int(min(x0,x1,x2))
    xmax = int(max(x0,x1,x2))
    ymin = int(min(y0,y1,y2))
    ymax = int(max(y0, y1, y2))
    if(xmin<0):xmin = 0
    if(ymin<0):ymin = 0
    if xmax >= 1000: xmax = 999
    if ymax >= 1000: ymax = 999
    for x in range(xmin,xmax+1):
        for y in range(ymin,ymax+1):
            lambda0, lambda1, lambda2 = baricentric(x0, x1, x2, y0, y1, y2, x, y)
            if lambda0 >= 0 and lambda1 >= 0 and lambda2 >= 0:
                z_interpolated = lambda0 * z0 + lambda1 * z1 + lambda2 * z2
                if z_interpolated < z_buffer[y][x]:
                    img[y, x] = color
                    z_buffer[y][x] = z_interpolated


def normal(element,v):
    vector1 = np.array([
            v[element[1] - 1][0] - v[element[2] - 1][0],
            v[element[1] - 1][1] - v[element[2] - 1][1],
            v[element[1] - 1][2] - v[element[2] - 1][2]
        ])
    vector2 = np.array([
            v[element[1] - 1][0] - v[element[0] - 1][0],
            v[element[1] - 1][1] - v[element[0] - 1][1],
            v[element[1] - 1][2] - v[element[0] - 1][2]
        ])
    vector = np.cross(vector1, vector2)
    return vector


def draw_rabbit(img_mat):
    file = open('model_1.obj')
    v = []
    f = []
    l = np.array([0, 0, 1])
    for s in file:
        sp = s.split()
        if (sp[0] == 'v'):
            v.append([float(sp[1]), float(sp[2]), float(sp[3])])
        if (sp[0] == 'f'):
            f.append([int(sp[1].split('/')[0]), int(sp[2].split('/')[0]), int(sp[3].split('/')[0])])
    for k in range(len(f)):
        norm_vec = normal(f[k], v)
        cos = np.dot(norm_vec, l) / np.linalg.norm(norm_vec)
        if cos < 0:
            color = [int(-255 * cos), int(-70 * cos), int(-200 * cos)]
            #color = [int(-255 * cos), 70, 200]

            x0 = float(v[f[k][0] - 1][0] * 6000) + 500
            y0 = float(v[f[k][0] - 1][1] * 6000) + 250
            x1 = float(v[f[k][1] - 1][0] * 6000) + 500
            y1 = float(v[f[k][1] - 1][1] * 6000) + 250
            x2 = float(v[f[k][2] - 1][0] * 6000) + 500
            y2 = float(v[f[k][2] - 1][1] * 6000) + 250
            z0 = v[f[k][0] - 1][2]
            z1 = v[f[k][1] - 1][2]
            z2 = v[f[k][2] - 1][2]
            triangle(x0, x1, x2, y0, y1, y2, img_mat, color,z0,z1,z2)
    img = ImageOps.flip(Image.fromarray(img_mat))
    img.save('rabbit.png')


def test_triangles(img_mat):
    #triangle(500, 400, 600, 500, 300, 400, img_mat, [255, 0, 0], 1, 1, 1)  # Красный
    triangle(-100, 100, 200, 500, 600, 400, img_mat, [0, 255, 0], 1, 1, 1)  # Зеленый
    triangle(400, 500, 600, 900, 950, 1100, img_mat, [255, 0, 255], 1, 1, 1)  # Пурпурный
    triangle(100, 102, 101, 100, 101, 102, img_mat, [0, 255, 255], 1, 1, 1)  # Голубой
    triangle(50, 950, 500, 50, 50, 950, img_mat, [128, 128, 250], 1, 1, 1)  # Серый
    triangle(200, 400, 300, 700, 700, 710, img_mat, [8, 50, 255], 1, 1, 1)  # Фиолетовый
    triangle(1200, 1300, 1500, -100, -300, -400, img_mat, [255, 0, 0], 1, 1, 1)
    img = ImageOps.flip(Image.fromarray(img_mat))
    img.save('test_triangles.png')

test_triangles(img_mat.copy())

draw_rabbit(img_mat)
