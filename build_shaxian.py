#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
沙县小吃门店 —— 写实风格 Blender 5.2 建模脚本
运行：blender -b --python build_shaxian.py -- --render
输出：同目录 shaxian_store.blend / shaxian_preview.png
"""
import bpy
import math
import os
import sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "shaxian_store.blend")
FONT_CANDIDATES = [
    os.path.join(HERE, "NotoSansCJKsc-Bold.otf"),
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]
FONT_PATH = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)
print(f"使用字体: {FONT_PATH}" if FONT_PATH else "警告: 未找到中文字体")

# ---------------------------------------------------------------- 基础工具
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.meshes, bpy.data.curves,
                   bpy.data.cameras, bpy.data.lights, bpy.data.images):
    for block in list(datablocks):
        if block.users == 0:
            datablocks.remove(block)

COL = {}
def col(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    COL[name] = c
    return c

for name in ('00_街道与人行道', '01_建筑与招牌', '02_遮阳棚', '03_橱窗与门',
             '04_店内陈设', '05_桌椅与食物', '06_路灯与邻店', '07_灯光与摄影机',
             '08_文字'):
    col(name)

ACTIVE = COL['01_建筑与招牌']
def use_col(name):
    global ACTIVE
    ACTIVE = COL[name]

def link(o):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    ACTIVE.objects.link(o)
    return o

def mat(name, color, rough=0.65, metal=0.0, emission=None):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission[0], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission[1]
    return m

def set_mat(o, m):
    o.data.materials.append(m)
    return o

def cube(name, loc, scale, material=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = link(bpy.context.object)
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = o.modifiers.new("bevel", 'BEVEL')
        mod.width = bevel
        mod.segments = 3
        o.modifiers.new("weighted_normal", 'WEIGHTED_NORMAL')
    if material:
        set_mat(o, material)
    return o

def cylinder(name, loc, radius, depth, material=None, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc)
    o = link(bpy.context.object)
    o.name = name
    if material:
        set_mat(o, material)
    return o

def plane(name, loc, scale, material=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = link(bpy.context.object)
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        set_mat(o, material)
    return o

def text_obj(name, body, loc, size, material, extrude=0.012, to_mesh=True):
    """创建面向 -Y 的中文文字；可选转换为网格，交付不依赖字体。"""
    curve = bpy.data.curves.new(name, type='FONT')
    curve.body = body
    curve.size = size
    curve.extrude = extrude
    curve.bevel_depth = 0.002
    curve.align_x = 'CENTER'
    curve.align_y = 'CENTER'
    if FONT_PATH and os.path.exists(FONT_PATH):
        curve.font = bpy.data.fonts.load(FONT_PATH)
    o = bpy.data.objects.new(name, curve)
    ACTIVE.objects.link(o)
    o.location = loc
    o.rotation_euler = (math.radians(90), 0, 0)
    set_mat(o, material)
    if to_mesh:
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.convert(target='MESH')
        o = bpy.context.object
    return o

def look_at(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()

# ---------------------------------------------------------------- 材质
M = {
    'wall':      mat('wall_cream',       (0.72, 0.69, 0.62), 0.92),
    'wall_side': mat('wall_side',        (0.55, 0.53, 0.48), 0.95),
    'trim':      mat('trim_red',         (0.66, 0.075, 0.055), 0.45),
    'sign_red':  mat('sign_red',         (0.70, 0.055, 0.045), 0.35),
    'gold':      mat('gold_letters',     (1.00, 0.80, 0.35), 0.24, 0.75,
                     emission=((1.0, 0.70, 0.30), 0.25)),
    'metal':     mat('brushed_metal',    (0.55, 0.58, 0.60), 0.33, 0.85),
    'dark':      mat('dark_frame',       (0.075, 0.085, 0.09), 0.45, 0.35),
    'cloth':     mat('awning_white',     (0.94, 0.90, 0.82), 0.88),
    'sidewalk':  mat('sidewalk',         (0.45, 0.44, 0.41), 0.95),
    'road':      mat('road_asphalt',     (0.09, 0.10, 0.11), 0.98),
    'wood':      mat('table_wood',       (0.40, 0.23, 0.11), 0.55),
    'bamboo':    mat('bamboo',           (0.75, 0.56, 0.27), 0.78),
    'bamboo_dk': mat('bamboo_dark',      (0.48, 0.32, 0.14), 0.85),
    'white':     mat('porcelain',        (0.95, 0.94, 0.90), 0.28),
    'dough':     mat('dumpling_dough',   (0.93, 0.87, 0.71), 0.8),
    'noodle':    mat('noodles',          (0.94, 0.76, 0.34), 0.68),
    'broth':     mat('broth',            (0.62, 0.37, 0.16), 0.30),
    'green':     mat('scallion',         (0.30, 0.50, 0.18), 0.75),
    'lightbox':  mat('lightbox_face',    (0.95, 0.90, 0.76), 0.6,
                     emission=((1.0, 0.85, 0.62), 0.35)),
    'steam':     mat('steam_white',      (0.95, 0.96, 0.98), 1.0,
                     emission=((0.9, 0.94, 1.0), 0.5)),
    'floor_in':  mat('interior_floor',   (0.35, 0.33, 0.30), 0.9),
    'wall_in':   mat('interior_wall',    (0.78, 0.74, 0.65), 0.9),
}
# 玻璃：透射为主，Cook-Torrance 着色；Cycles 下不做 alpha 混合，保留真实折射
glass = mat('window_glass', (0.96, 0.98, 0.97), 0.02)
gb = glass.node_tree.nodes.get("Principled BSDF")
gb.inputs["Transmission Weight"].default_value = 0.98
gb.inputs["IOR"].default_value = 1.02
gb.inputs["Alpha"].default_value = 1.0
# 降低反射，让透射更清晰
gb.inputs["Specular IOR Level"].default_value = 0.18
M['glass'] = glass
# 蒸汽半透明：用 alpha + dithered，避免实心白柱
M['steam'].surface_render_method = 'DITHERED'
M['steam'].node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.28

# ---------------------------------------------------------------- 地面与街道
use_col('00_街道与人行道')
plane('人行道', (0, 0, 0.015), (36, 9, 1), M['sidewalk'])
plane('马路', (0, -6.5, 0.005), (36, 8, 1), M['road'])
cube('路缘石', (0, -2.1, 0.10), (36, 0.30, 0.20), M['wall_side'])
for x in range(-16, 17, 2):
    cube(f'地砖缝_{x}', (x, 0, 0.027), (0.018, 4.2, 0.004), M['wall_side'])
for y in (-1.4, 0.7, 2.8):
    cube(f'地砖横缝_{y}', (0, y, 0.027), (36, 0.018, 0.004), M['wall_side'])

# ---------------------------------------------------------------- 建筑主体
use_col('01_建筑与招牌')
# 主体做成开口盒：后墙/侧墙/顶板/底板，正面留出真实门窗洞口
cube('店铺后墙', (0, 3.95, 2.5), (12, 0.15, 5), M['wall'])
cube('店铺侧墙_左', (-5.93, 2.0, 2.5), (0.15, 4, 5), M['wall'])
cube('店铺侧墙_右', (5.93, 2.0, 2.5), (0.15, 4, 5), M['wall'])
cube('店铺顶板', (0, 2.0, 4.95), (12, 4, 0.15), M['wall'])
cube('店铺底板', (0, 2.0, 0.05), (12, 4, 0.10), M['wall'])
# 正面开洞：用四块墙体围出门窗洞口，而不是实心箱体
for name, loc, size in [
    ('正面墙_左', (-5.35, -0.02, 1.55), (1.3, 0.12, 3.1)),
    ('正面墙_中', (0.20, -0.02, 1.55), (0.9, 0.12, 3.1)),
    ('正面墙_右', (5.55, -0.02, 1.55), (0.9, 0.12, 3.1)),
    ('正面墙_上', (0, -0.02, 3.45), (12, 0.12, 0.7)),
]:
    cube(name, loc, size, M['wall'])
for x in (-5.9, 5.9):
    cube(f'立柱_{x}', (x, -0.04, 2.5), (0.34, 0.34, 5), M['wall_side'], 0.03)
cube('顶部横檐', (0, -0.06, 5.03), (12.5, 0.55, 0.22), M['trim'], 0.04)
cube('顶部压线', (0, -0.28, 5.12), (12.5, 0.10, 0.08), M['gold'], 0.015)

# 招牌（红底金字，前方略低于横檐）
cube('招牌底板', (0, -0.18, 4.25), (8.4, 0.24, 1.34), M['sign_red'], 0.06)
cube('招牌金边', (0, -0.315, 4.25), (8.10, 0.04, 1.10), M['trim'], 0.01)
cube('招牌内底', (0, -0.34, 4.25), (7.98, 0.03, 0.98), M['sign_red'], 0.008)
# 字放在金边前面；挤出成网格，避免字体依赖
use_col('08_文字')
text_obj('招牌_沙县小吃', '沙县小吃', (0, -0.39, 4.29), 0.90, M['gold'], 0.015)
text_obj('招牌_英文', 'SHAXIAN SNACKS', (0, -0.39, 3.82), 0.17, M['gold'], 0.004)
use_col('01_建筑与招牌')
for x in (-3.7, 0, 3.7):
    cylinder(f'射灯座_{x}', (x, -0.35, 4.96), 0.09, 0.12, M['dark'], 24)
    ld = bpy.data.lights.new(f'招牌射灯光_{x}', type='SPOT')
    ld.energy = 180
    ld.spot_size = math.radians(42)
    ld.spot_blend = 0.4
    ld.color = (1.0, 0.88, 0.68)
    lo = bpy.data.objects.new(f'招牌射灯_{x}', ld)
    COL['07_灯光与摄影机'].objects.link(lo)
    lo.location = (x, -0.42, 4.93)
    look_at(lo, (x * 0.85, -0.4, 4.2))

# ---------------------------------------------------------------- 遮阳棚
use_col('02_遮阳棚')
# 棚布做成有厚度的斜面：后高前低，前沿 y≈-1.95，高度≈3.10
for i in range(8):
    x = -5.25 + i * 1.5
    stripe_mat = M['trim'] if i % 2 == 0 else M['cloth']
    s = cube(f'棚布_{i:02d}_' + ('红' if i % 2 == 0 else '白'),
             (x, -1.05, 3.48), (1.5, 2.0, 0.06), stripe_mat)
    s.rotation_euler.x = math.radians(-12)
# 前檐波浪边
for i in range(24):
    x = -5.75 + i * 0.5
    cube(f'棚沿齿_{i:02d}', (x, -2.01, 3.20), (0.50, 0.10, 0.18),
         M['trim'] if i % 2 == 0 else M['cloth'])
# 棚架
for x in (-5.9, 5.9):
    rod = cylinder(f'棚架_{x}', (x, -1.08, 3.30), 0.045, 2.1, M['metal'], 16)
    rod.rotation_euler.x = math.radians(78)

# ---------------------------------------------------------------- 橱窗与玻璃门
use_col('03_橱窗与门')
def glass_panel(name, loc, size):
    """玻璃 + 四边框，便于透过玻璃看到店内。"""
    x, y, z = loc
    w, _, h = size
    cube(name + '_玻璃', loc, size, M['glass'])
    for suffix, p, s in [
        ('_上框', (x, y, z + h / 2), (w + 0.04, 0.06, 0.035)),
        ('_下框', (x, y, z - h / 2), (w + 0.04, 0.06, 0.035)),
        ('_左框', (x - w / 2, y, z), (0.035, 0.06, h)),
        ('_右框', (x + w / 2, y, z), (0.035, 0.06, h)),
    ]:
        cube(name + suffix, p, s, M['dark'])

# 左橱窗：位于门窗洞范围 x∈[-4.7,-0.05]
glass_panel('橱窗', (-2.35, -0.12, 1.55), (4.6, 0.025, 2.9))
cube('橱窗中横梁', (-2.35, -0.15, 1.55), (4.6, 0.05, 0.05), M['metal'])
# 右玻璃门：双扇，x∈[0.65,5.1]
for i, x in enumerate((1.82, 4.05)):
    glass_panel(f'玻璃门_{i+1}', (x, -0.12, 1.55), (2.15, 0.025, 2.9))
    for hx in (x + 0.82, x - 0.82):
        cylinder(f'门把手_{i+1}_{hx}', (hx, -0.20, 1.50), 0.022, 0.36, M['metal'], 12)
cube('门顶横梁', (2.9, -0.16, 3.05), (4.5, 0.06, 0.08), M['metal'])
use_col('08_文字')
text_obj('门贴_营业中', '营业中', (1.85, -0.17, 2.55), 0.24, M['trim'], 0.004)

# ---------------------------------------------------------------- 店内陈设
use_col('04_店内陈设')
cube('店内地板', (0, 1.8, 0.04), (11.6, 3.9, 0.08), M['floor_in'])
cube('店内后墙', (0, 3.85, 2.0), (11.6, 0.10, 4.0), M['wall_in'])
# 竹蒸笼堆（放在橱窗后 0.8m，透过玻璃可见）
for i in range(4):
    z = 0.85 + i * 0.30
    cylinder(f'蒸笼_{i+1}', (-3.9, 0.28, z), 0.44, 0.27, M['bamboo'], 40)
    cylinder(f'蒸笼箍_{i+1}', (-3.9, 0.28, z + 0.135), 0.45, 0.025, M['bamboo_dk'], 40)
    for k in range(12):
        a = 2 * math.pi * k / 12
        cube(f'蒸笼编织_{i+1}_{k:02d}',
             (-3.9 + 0.445 * math.cos(a), 0.28 + 0.445 * math.sin(a), z),
             (0.012, 0.05, 0.26), M['bamboo_dk'])
cylinder('蒸笼盖', (-3.9, 0.28, 2.12), 0.46, 0.07, M['bamboo'], 40)
# 蒸汽：几缕错落的半透明细柱
for i in range(7):
    x = -4.25 + i * 0.12
    o = cylinder(f'蒸汽_{i+1}', (x, 0.28 + 0.05 * math.sin(i), 2.45 + i * 0.07),
                 0.035, 0.55 + 0.1 * (i % 3), M['steam'], 10)
    o.rotation_euler.y = math.radians(12 * (1 if i % 2 else -1))
# 柜台与暖光
cube('柜台', (2.4, 2.3, 0.55), (4.0, 0.8, 1.1), M['wood'], 0.02)
cube('柜台台面', (2.4, 2.3, 1.12), (4.2, 0.95, 0.08), M['white'], 0.02)
for x in (-2.5, 2.5):
    ld = bpy.data.lights.new(f'店内暖光_{x}', type='AREA')
    ld.energy = 260
    ld.shape = 'RECTANGLE'
    ld.size = 1.6
    ld.size_y = 0.8
    ld.color = (1.0, 0.72, 0.42)
    lo = bpy.data.objects.new(f'店内暖光_{x}', ld)
    COL['07_灯光与摄影机'].objects.link(lo)
    lo.location = (x, 1.0, 3.9)
    look_at(lo, (x, -0.3, 1.3))

# ---------------------------------------------------------------- 菜单灯箱
use_col('01_建筑与招牌')
cube('菜单灯箱底', (4.10, -2.12, 3.00), (2.5, 0.16, 0.62), M['dark'], 0.03)
cube('菜单灯箱面', (4.10, -2.21, 3.00), (2.36, 0.03, 0.52), M['lightbox'])
use_col('08_文字')
text_obj('灯箱_标题', '沙县小吃', (4.10, -2.24, 3.13), 0.18, M['trim'], 0.003)
text_obj('灯箱_菜品', '拌面 蒸饺 馄饨 炖罐', (4.10, -2.24, 2.87), 0.10, M['dark'], 0.003)

# ---------------------------------------------------------------- 门前桌椅与食物
use_col('05_桌椅与食物')
cube('桌面', (-2.9, -3.3, 0.78), (1.9, 1.1, 0.09), M['wood'], 0.03)
for dx in (-0.78, 0.78):
    for dy in (-0.42, 0.42):
        cube(f'桌腿_{dx}_{dy}', (-2.9 + dx, -3.3 + dy, 0.38), (0.09, 0.09, 0.76), M['wood'])
for sx in (-4.35, -1.45):
    cube(f'凳面_{sx}', (sx, -3.3, 0.48), (0.46, 0.46, 0.07), M['wood'], 0.02)
    for dx in (-0.15, 0.15):
        for dy in (-0.15, 0.15):
            cube(f'凳腿_{sx}_{dx}_{dy}', (sx + dx, -3.3 + dy, 0.23),
                 (0.055, 0.055, 0.46), M['wood'])
# 拌面碗 + 面条 + 葱花 + 筷子
cylinder('面碗', (-2.95, -3.25, 0.86), 0.21, 0.12, M['white'], 40)
cylinder('面条', (-2.95, -3.25, 0.93), 0.18, 0.025, M['noodle'], 40)
for i in range(7):
    a = i * 2 * math.pi / 7
    bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.012,
                                     location=(-2.95 + 0.07 * math.cos(a),
                                               -3.25 + 0.07 * math.sin(a), 0.95))
    o = link(bpy.context.object)
    o.name = f'面条卷_{i+1}'
    set_mat(o, M['noodle'])
for i in range(5):
    a = i * 2.1
    cube(f'葱花_{i+1}', (-2.95 + 0.10 * math.cos(a), -3.25 + 0.10 * math.sin(a), 0.96),
         (0.022, 0.022, 0.006), M['green'])
for i in range(2):
    ch = cylinder(f'筷子_{i+1}', (-2.62, -3.27 + i * 0.04, 0.96), 0.008, 0.52, M['bamboo'], 8)
    ch.rotation_euler.y = math.radians(72)
    ch.rotation_euler.z = math.radians(-18)
# 第二个碗（馄饨）
cylinder('馄饨碗', (-3.45, -3.55, 0.86), 0.17, 0.11, M['white'], 40)
cylinder('馄饨汤', (-3.45, -3.55, 0.92), 0.15, 0.02, M['broth'], 40)
for i in range(4):
    a = i * math.pi / 2
    cube(f'馄饨_{i+1}', (-3.45 + 0.06 * math.cos(a), -3.55 + 0.06 * math.sin(a), 0.94),
         (0.065, 0.055, 0.045), M['dough'])

# ---------------------------------------------------------------- 路灯与邻店
use_col('06_路灯与邻店')
cylinder('路灯杆', (7.8, -2.7, 2.2), 0.075, 4.4, M['metal'], 24)
cylinder('路灯基座', (7.8, -2.7, 0.08), 0.20, 0.16, M['dark'], 24)
cube('路灯臂', (7.45, -2.7, 4.35), (0.85, 0.09, 0.09), M['metal'])
cylinder('路灯头', (7.05, -2.7, 4.30), 0.19, 0.10, M['dark'], 24)
ld = bpy.data.lights.new('路灯光', type='POINT')
ld.energy = 500
ld.color = (1.0, 0.78, 0.50)
ld.shadow_soft_size = 0.25
lo = bpy.data.objects.new('路灯光源', ld)
COL['07_灯光与摄影机'].objects.link(lo)
lo.location = (7.05, -2.7, 4.15)
# 邻店做成简单但有门窗轮廓的体块，避免大块空白墙
for sx, name in ((-10.3, '邻店左'), (10.3, '邻店右')):
    cube(name, (sx, 1.0, 2.0), (5.2, 4, 4), M['wall_side'])
    cube(name + '_檐', (sx, -1.02, 4.02), (5.3, 0.25, 0.18), M['dark'])
    cube(name + '_窗', (sx, -1.03, 1.8), (3.6, 0.05, 2.2), M['dark'])

# ---------------------------------------------------------------- 摄影机与灯光
use_col('07_灯光与摄影机')
bpy.ops.object.camera_add(location=(9.8, -12.6, 5.6))
cam = link(bpy.context.object)
cam.name = '主摄像机_35mm'
look_at(cam, (-0.2, 0.2, 2.55))
cam.data.lens = 35
cam.data.sensor_width = 36
cam.data.dof.use_dof = False
bpy.context.scene.camera = cam

# 黄昏夕阳：低角度、暖色，从画面右后方照向门面
sun_d = bpy.data.lights.new('夕阳', type='SUN')
sun_d.energy = 2.3
sun_d.color = (1.0, 0.62, 0.36)
sun_d.angle = math.radians(2.5)
sun = bpy.data.objects.new('夕阳', sun_d)
ACTIVE.objects.link(sun)
sun.rotation_euler = (math.radians(58), math.radians(-12), math.radians(-32))
# 补一盏柔和天光（大面积冷色面光），让暗部不死黑
sky_d = bpy.data.lights.new('天空补光', type='AREA')
sky_d.energy = 300
sky_d.shape = 'RECTANGLE'
sky_d.size = 14
sky_d.size_y = 8
sky_d.color = (0.62, 0.76, 1.0)
sky = bpy.data.objects.new('天空补光', sky_d)
ACTIVE.objects.link(sky)
sky.location = (-6, -8, 9)
look_at(sky, (0, 0, 2))

# 黄昏渐变天空
world = bpy.context.scene.world or bpy.data.worlds.new('World')
bpy.context.scene.world = world
world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld')
bg = nt.nodes.new('ShaderNodeBackground')
tex = nt.nodes.new('ShaderNodeTexGradient')
tex.gradient_type = 'LINEAR'
mapping = nt.nodes.new('ShaderNodeMapping')
coord = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.30
ramp.color_ramp.elements[0].color = (0.78, 0.40, 0.28, 1)
ramp.color_ramp.elements[1].position = 0.72
ramp.color_ramp.elements[1].color = (0.30, 0.40, 0.62, 1)
nt.links.new(coord.outputs['Generated'], mapping.inputs['Vector'])
nt.links.new(mapping.outputs['Vector'], tex.inputs['Vector'])
nt.links.new(tex.outputs['Fac'], ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 0.7
nt.links.new(bg.outputs['Background'], out.inputs['Surface'])

# ---------------------------------------------------------------- 渲染设置
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(HERE, 'shaxian_preview.png')
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = 0.0
scene.camera.data.clip_end = 200

# 清理文字转换后残留的字体数据块，确保 .blend 不依赖系统中文字体
for f in list(bpy.data.fonts):
    bpy.data.fonts.remove(f)

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print(f'SAVED: {OUT}')
print(f'OBJECTS: {len(bpy.data.objects)}')
print(f'COLLECTIONS: {[c.name for c in COL.values()]}')

if '--render' in sys.argv:
    import time
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'RENDERED: {scene.render.filepath} in {time.time() - t:.1f}s')
