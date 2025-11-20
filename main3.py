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



def Rotation(x, y, z):
    angleA = math.radians(30);
    angleB = math.radians(190)
    angleY = math.radians(15);
    R = np.array([[1, 0, 0], [0, math.cos(angleA), math.sin(angleA)],
    [0, -math.sin(angleA), math.cos(angleA)]]) @ np.array([[math.cos(angleB), 0, math.sin(angleB)],
    [0, 1, 0], [-math.sin(angleB), 0, math.cos(angleB)]]) @ np.array([[math.cos(angleY), math.sin(angleY), 0],
    [-math.sin(angleY), math.cos(angleY), 0], [0, 0, 1]])

    rotated = R @ np.array([x, y, z])

    # Сдвиг
    x1 = rotated[0] - 0.002
    y1 = rotated[1] - 0.038
    z1 = rotated[2] + 1

    size = 6200
    u = (size * x1 / z1) + 500
    v = (size * y1 / z1) + 500

    return x1, y1, z1, u, v

def draw_rabbit(img_mat):
    file = open('model_1.obj')
    vertices = []
    f = []
    l = np.array([0, 0, 1])
    for s in file:
        sp = s.split()
        if (sp[0] == 'v'):
            vertices.append([float(sp[1]), float(sp[2]), float(sp[3])])
        if (sp[0] == 'f'):
            f.append([int(sp[1].split('/')[0]), int(sp[2].split('/')[0]), int(sp[3].split('/')[0])])


    #поворот
    transformV = []
    scrinCoord = []
    for i in range(len(vertices)):
        x_rot, y_rot, z_rot, u, v = Rotation(vertices[i][0], vertices[i][1], vertices[i][2])
        transformV.append([x_rot, y_rot, z_rot])
        scrinCoord.append([u,v])


    for k in range(len(f)):
        norm_vec = normal(f[k], transformV)
        cos = np.dot(norm_vec, l) / np.linalg.norm(norm_vec)

        if cos < 0:

            color = [int(-255 * cos), int(-70 * cos), int(-200 * cos)]
            x0 = float(scrinCoord[f[k][0] - 1][0])
            y0 = float(scrinCoord[f[k][0] - 1][1])
            x1 = float(scrinCoord[f[k][1] - 1][0])
            y1 = float(scrinCoord[f[k][1] - 1][1])
            x2 = float(scrinCoord[f[k][2] - 1][0])
            y2 = float(scrinCoord[f[k][2] - 1][1])
            z0 = transformV[f[k][0] - 1][2]
            z1 = transformV[f[k][1] - 1][2]
            z2 = transformV[f[k][2] - 1][2]

            triangle(x0, x1, x2, y0, y1, y2, img_mat, color, z0, z1, z2)


    img = ImageOps.flip(Image.fromarray(img_mat))
    img.save('rotation_rabbit.png')


draw_rabbit(img_mat)