# 沙县小吃门店 · Blender 场景与交互预览

写实风格的「沙县小吃」门店模型，黄昏灯光、35mm 三分之四视角；附带可在浏览器里旋转、缩放、点击热点查看细节的独立网页。

## 文件

- `build_shaxian.py` — Blender 5.2 建模脚本，运行后生成 `shaxian_store.blend`
- `shaxian_store.blend` — Blender 场景（228 个对象，按集合分组，所有中文文字已转网格）
- `shaxian_preview.png` — Cycles 渲染预览图（1280×900）
- `export_web.py` — 从 .blend 导出网页用 `shaxian.glb` 的脚本
- `web/` — 独立网页（Three.js 库已本地化，无需 CDN）
- `.github/workflows/deploy.yml` — 推送 main 后自动部署到 GitHub Pages

## 本地查看网页

ES Module 需要通过 HTTP 打开（不能直接双击 index.html）：

```bash
cd web
python -m http.server 8765
```

浏览器访问 <https://youren1320.github.io/shaxian-store/>。左键拖拽旋转、滚轮缩放、右键平移，点击画面中的橙色光点查看各部位说明。

## 重新生成模型

```bash
"E:\Programs\Blender\blender.exe" -b --python build_shaxian.py -- --render
"E:\Programs\Blender\blender.exe" -b shaxian_store.blend --python export_web.py
```

## 场景内容

红底金字招牌、红白条纹遮阳棚、透射玻璃橱窗与门、橱窗内竹蒸笼与蒸汽、菜单灯箱、门前木桌木凳与拌面碗筷、人行道马路、路灯与店内暖光。
