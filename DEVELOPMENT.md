# 继续开发
1. 解压工程并保留已有原稿。每个新字对应一个独立 Unicode 编码; 模型必须逐字手绘完整中心线 SVG path d，不自动拼接、不借用其他字体。
2. 将新字稿用 UTF-8 TSV 保存（字符 TAB 完整路径），执行 python integrate_batches.py 新批次.tsv。脚本只保存与审查路径，不设计字形。原始原稿与修订前稿须单独保留。
3. python strict_motif_audit.py 和 python source_repetition_audit.py 用于识别完全相同的长多笔片段。通过审查的旧版本原稿应保留；新稿与旧稿发生长片段冲突时优先隔离新稿，实在不确定则另行视觉复核，不让脚本变形或掩盖重复。
4. python build.py、python validate.py（全量样张）或 python validate.py --sample（7 页抽样），python specimen.py，python make_demo.py，node test_demo_logic.js。依赖需安装 requirements.txt 及 GEOS C 共享库。当前在 Linux 环境验证；未实测 Windows 构建链。
5. python standard_coverage_full.py 核验实际编译码位，不只统计 SVG 文件。制表符为全 EM 对齐；要让连续多行框线正确连接，请设置行高为 1em 并禁用额外段间距。字体只有单色 Emoji，不包含彩色或组合序列。
6. verify_source.py 核对此版本的原始路径证明与 SHA。扩展后必须生成新的覆盖与来源清单，并逐字核验语义，不把单纯码位计数当作专业视觉验收。
7. 若本版含 vertical_features.fea，可执行 python vertical_proof.py 检查真实 GSUB vert/vrt2 映射及 RAQM 竖排试样；这些替代字形有各自原始手写 SVG，不是旋转或生成。Linux 默认并行编译 TTF/CFF，设置 GPTFONT_PARALLEL=0 可顺序编译，Windows 自动顺序。所有实际字体格式仍逐一验证。
8. 可执行 python make_font_lab.py && node test_font_lab.js，生成自包含离线试写和码位浏览页面。其 WOFF2 内嵌的是本项目实际编译字体，不生成任何新字形。实际浏览器加载尚未在本环境复核。
9. 可选更严格原稿审查：relative_motif_audit.py 检查四笔以上复杂片段在平移归一化后的完全重复；stroke_risk_audit.py 仅借用 Unicode Unihan 事实性的笔画计数，识别极端差异以供人工复核。手写连接笔画与标准笔画计数不同，两项均为风险筛查，不自动修改几何或复制部件。
10. python supplementary_proof.py 核验所有扩展 B 实际 format 12 编码与独立字形，并实际渲染抽样；python multilingual_proof.py 渲染真实字体的拉丁/音标多语样张（缺字明示）。whole_path_audit.py 检查完整路径的精确重复（包含单笔符号），以提前发现重复风险；build.py 的编译预检另核验真实轮廓重复与边界。若发现风险应由模型独立重绘或隔离，不以移动/抖动坐标作为修复。
11. 本版新增手工选定的 GPOS kern 字距文件，请勿自动生成任何字符笔画。修改 kerning_features.fea 只改变排版字距；重新编译后执行 kerning_proof.py 核验全部 33 个实际字距对、字形保守包围盒间距和 RAQM 的真实字距效果；kerning_visual.py 输出真实字距开关对比图。
12. python math_proof.py 生成实际字体的数学、货币符号样句测试，如有缺字将明示，不借系统字体假冒原稿。扩展希腊语/修饰字母、上下标及常见货币符号采用相应字距；这只改变度量，不改变独立原始字形。
