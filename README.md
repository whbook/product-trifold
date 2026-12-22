# 产品三折页

本目录用于存放多个产品的 A4 双面三折页。每个产品独立成稿，共用字体、折页骨架和预览脚本。

## 目录

```text
三折页海报设计/
  index.html                 产品目录
  shared/
    css/trifold.css          A4 三折页通用版式与打印规则
    css/series.css           系列章首、正文基础样式与预览缩放
    css/catalog.css          目录页样式
    js/preview.js            单面预览参数
    fonts/                   思源宋体、思源黑体
  products/
    artwiki/                 艺术维基
      index.html
      artwiki.css
      assets/
    touchdown/               触点通
      index.html
      touchdown.css
      assets/
    guanzhi/                 观致
      index.html
      guanzhi.css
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
- 触点通：http://127.0.0.1:8765/products/touchdown/
- 观致：http://127.0.0.1:8765/products/guanzhi/

单面核对可用：

- http://127.0.0.1:8765/products/artwiki/?sheet=outside
- http://127.0.0.1:8765/products/artwiki/?sheet=inside

当前阶段只改 HTML，不导出 PDF。确认版式后再导出。

## 观致本版依据

- 外面从左到右为巡展推介、应用场景、产品简介；内面为展播与互动、管理与推广、作品放大精赏。通栏使用《沉浸式古画展厅中的凝望者》。
- 文案、资源规模、标志、古画与界面图取自 `111.pdf`，主色为手册标题橙 `#E98F2F`。
- 封底落款为文化发展出版社，业务电话 18611214321（石文芳）。
- [应用画廊](https://longmai.link/hualang)的现场图按原始编号保存为 `site-编号.jpg`，其中 1 号取视频首帧。封底另附[产品介绍视频](https://longmai.link/guanzhi)二维码。

## 触点通本版依据

- 外面从左到右为内折页、封底、封面（97 / 100 / 100 mm），内面镜像对位。
- 封面为整幅月夜山水插画 `assets/moon-river.jpg`。内面横幅保留原 Banner 的布局，末栏按官网和产品首页更新为“益于智”。
- 简介采用指定原文，八大栏目、三项工具与联想题有奖竞猜依据[触点通官网](https://longmai.link/touchdown)。
- 封底写适用对象：教育院校、公共文化机构、其他各类单位。
- 落款只写文化发展出版社，业务电话 18611214321（石文芳）。

## 艺术维基本版依据

- 文案主要参考《艺术维基产品介绍手册-2026》
- 版权说明沿用手册正文，不写入 CC0 介绍小字
- 产品特点保留体量、类目、品质、元数据、检索与技术功能
- 超大体积作品展示使用手册中的布隆齐诺局部递进图
- 规模数据按 2026年12月21日统计更新
- 落款只写文化发展出版社，业务电话 18611214321（石文芳）
