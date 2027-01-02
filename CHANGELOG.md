# GPT Font · 变更与交付记录

本项目按真实可见的独立 SVG 原稿统计（空格、.notdef、同一字符的编码映射均不作为新的可见字形计数）。所有版本均为字体开发预览，不宣称已经全部专业逐字审校。

- v0.0.2：原 112 字符独立手绘 SVG 基础保留。
- v0.1.5：13,611 个可见字形三格式验证并交付，含 GB2312 全部 6,763 个汉字码位。
- v0.1.7：16,669 个可见字形交付。GB2312 完整 7,445 码位（含符号、标点和空格）；基本注音符号独立修订。
- v0.1.8：19,109 个可见字形实际验证快照。新增独立竖排替代字形、GSUB vert/vrt2、离线字体工作室、韩文有限覆盖。
- v0.1.9：21,427 个可见字形（19,746 个汉字）。完整 ZIP、独立 TTF 和实际渲染样张交付，包含源码、审校记录和验证报告。
- v0.2.0：23,176 个可见字形（21,092 个汉字），所有三格式实际通过验证；36 个结构修订已整合、单码位 Emoji 覆盖继续扩展。引入额外的平移归一化复杂片段风险检查，发现需要独立重绘的 28 字；因此本版作为内部可追溯审阅快照，正式下一阶段交付待其重绘与再次校验。
- v0.2.1：进一步扩展字形，同时应用 53 个结构修订与 28 个更严格原创审查后的独立整字重绘；最终全库的平移归一化复杂重复风险组清零。实际字体覆盖与格式验收见本版 JSON 报告。
- v0.2.2：新增首批 CJK 扩展 B 原创路径和拉丁扩展/IPA 字母，应用 14 个新的已有字形独立结构修订、9 个扩展 B 候选独立重绘；保留三格式精确 CFF 编码修复，新增实际补充平面码位、轮廓和度量检查。真实独立字形数与测试以本版报告为准。
- v0.2.3：继续扩展 CJK 补充平面、标点/货币/数学/技术符号以及实用多语缺字，应用 11 项现有汉字独立重绘、5 项拉丁/IPA 独立重绘与一项补充平面比例修订。新增 33 手工选定的 GPOS 拉丁字距对，检查实际字距与轮廓无碰撞；新增完整原始路径重复风险审查，发现的两个精确重复符号隔离后分别独立重绘。真实编译覆盖、测试以本版报告为准。
- v0.2.4：独立原稿扩展至 40k 规模、GBK 接近完整，扩展 B 新增大量手写字形，Greek Extended / IPA / 越南语与技术符号扩充。7 项已有汉字与9 项数学/技术符号独立重绘；新增全量原始路径精确重复筛查，独立保留原稿，隔离不确定候选。保留 GPOS kern、竖排、多语实际测试；修订货币、希腊扩展、上下标的横向排版度量（不改原始形状）。

## v0.2.5
- 45,225 original SVG paths, 40,918 Han. Complete basic CJK and GBK Han repertoire at source; Unicode Extension B 15,127. Independent paths for all 128 box symbols and 63 halfwidth punctuation/kana; conservative codepage metadata based on actual mapping.
- Full prior 40,623 source snapshot preserved, source provenance verification pass; newly quarantined drafts excluded.

## Unreleased · Latin spacing & metadata (Google Fonts review)
- Latin side bearings retuned following Google Fonts onboarding feedback: narrow glyphs (i, l, punctuation) use symmetric 50-unit bearings with no advance floor; right-open r/f/t use a 30-unit right bearing; j uses a 25-unit left bearing; space advance 500 → 280. Outlines unchanged (horizontal translation only where the left bearing changed).
- Metadata: OS/2 vendor ID set to `PPX `; name table now carries copyright (nameID 0), vendor URL (11), license description (13) and license URL (14) for SIL OFL 1.1.

## v0.2.6 · Final overnight snapshot
- 50,718 literal independent visible originals (46,407 unified Han and 40 compatibility Han). New 5,493 accepted, 245 quarantined.
- 615 additional distinct visual review samples, 101 independent complete manual redesigns, previous originals archived.
- Added final four Japanese compatibility glyphs from factual IDS, actual CP932 mapping to be verified.
- Lossless atomic WOFF2 encoding uses moderate Brotli quality, no changes to source geometry.
