# 产品三折页

本目录用于存放多个产品的 A4 双面三折页。每个产品独立成稿，共用字体、折页骨架和预览脚本。

## 目录

```text
三折页海报设计/
  index.html                 产品目录
  shared/
    css/trifold.css          A4 三折页通用版式与打印规则
    css/catalog.css          目录页样式
    js/preview.js            单面预览参数
    fonts/                   思源宋体、思源黑体
  products/
    artwiki/                 艺术维基
      index.html
      artwiki.css
      assets/
```

以后新增产品时，复制 `products/artwiki/` 为新目录，替换文案、图片和产品样式即可。通用折线、纸张尺寸和打印规则不要写进产品目录。

## 本地预览

在本目录运行：

```powershell
python -m http.server 8765
```

浏览器打开：

- 目录：http://127.0.0.1:8765/
- 艺术维基：http://127.0.0.1:8765/products/artwiki/

单面核对可用：

- http://127.0.0.1:8765/products/artwiki/?sheet=outside
- http://127.0.0.1:8765/products/artwiki/?sheet=inside

当前阶段只改 HTML，不导出 PDF。确认版式后再导出。

## 艺术维基本版依据

- 文案主要参考《艺术维基产品介绍手册-2026》
- 版权说明沿用手册正文，不写入 CC0 介绍小字
- 产品特点保留体量、类目、品质、元数据、检索与技术功能
- 超大体积作品展示使用手册中的布隆齐诺局部递进图
- 规模数据按 2026年12月21日统计更新
- 落款只写文化发展出版社，业务电话 18611214321（石文芳）
