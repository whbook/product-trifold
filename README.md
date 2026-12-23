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
    aibook/                  妙笔书生
      index.html
      aibook.css
      assets/
    epochai/                 AI数字编年史
      index.html
      epochai.css
      assets/
```

以后新增产品时，复制 `products/artwiki/` 为新目录，替换文案、图片和产品样式即可。通用折线、纸张尺寸和打印规则不要写进产品目录。

## 卷折（C 折）拼版

- 外面（印刷面 A）从左到右：①封底｜②封面｜③内折页，宽 100 / 100 / 97 mm。
- 里面（印刷面 B）从左到右：④内左｜⑤内中｜⑥内右，宽 97 / 100 / 100 mm。
- 双面印刷时保持上下方向一致，左右翻面。①与⑥、②与⑤、③与④分别背靠背。
- 以 A 面朝自己为准，先将右侧③向纸背折到②背后，再将左侧①向纸背折过去盖住③。合起时②为封面，向左翻开后先看到③。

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
- 妙笔书生：http://127.0.0.1:8765/products/aibook/
- AI数字编年史：http://127.0.0.1:8765/products/epochai/

单面核对可用：

- http://127.0.0.1:8765/products/artwiki/?sheet=outside
- http://127.0.0.1:8765/products/artwiki/?sheet=inside

当前阶段只改 HTML，不导出 PDF。确认版式后再导出。

## AI数字编年史本版依据

- 封面采用供图 `PixPin_2026-12-23_09-22-24.png`（本地同像素素材 `assets/robot.png`），保留原字标，副标题为“地方与行业史志文献智能应用解决方案”，网址为 http://epochai2.longmaiyun.cn 。
- 内折页介绍行业现状与 AI 对文史研究的作用。内面依次呈现史料溯源、数据集与训练、平台方案、建设路径及项目优势。使用栏内示意图，不使用通栏长卷、具体史事或项目案例。
- 准确度 99.97% 及抽样核验脚注来自本版供稿，不代表所有项目的交付保证。
- 封底列出适用单位和联系方式，工作平台二维码指向 https://epochai2.longmaiyun.cn/ 。
- 封底联系信息：文化发展出版社，石女士，186-1121-4321。方案二维码指向 https://longmai.link/epochai_readme 。

## 妙笔书生本版依据

- 产品简介突出本地资料取材和批量长篇写作。按本次供稿列出单次生成成本与耗时估算，不作为套餐报价或固定交付承诺。影响因素见[帮助文档](https://aibook.longmaiyun.cn/docs)。
- 内面按[产品官网](https://aibook.longmaiyun.cn/)介绍三类应用场景与八项核心能力。封面由《妙笔书生-视频封面-16x9.jpg》改为竖版，内面年画示例取自“妙笔书生整体介绍”宣传片原画。
- 封底选取[官网样书](https://aibook.longmaiyun.cn/samples)中的电商经营之道、管理学读本、量子物理科普图书三个主题。电商经营之道共 10 本，列出其中 5 本并以“共10本，略……”收束；其余两主题各列 5 本。点击书名可直接试读。成品字数按万字取整。
- 封底落款与业务电话沿用系列稿。

## 观致本版依据

- 外面从左到右为应用场景、观致及产品简介、巡展推介；内面为展播与互动、管理与推广、作品放大精赏。通栏使用《沉浸式古画展厅中的凝望者》。
- 文案、资源规模、标志、古画与界面图取自 `111.pdf`，主色为手册标题橙 `#E98F2F`。
- 封底落款为文化发展出版社，业务电话 18611214321（石文芳）。
- [应用画廊](https://longmai.link/hualang)的现场图按原始编号保存为 `site-编号.jpg`，其中 1 号取视频首帧。封底另附[产品介绍视频](https://longmai.link/guanzhi)二维码。

## 触点通本版依据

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
