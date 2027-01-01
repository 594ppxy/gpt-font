# GPT Font · 原创 AI 手写字体

GPT Font 是一款由 AI 逐字独立绘制的多语言手写字体。它以自然、轻盈、简洁的笔迹为设计方向，不套用现有字体，也不通过脚本拼接笔画生成字形：每个字都有一份独立的 SVG 原稿，程序只负责保存、轮廓转换、编译与检验。

## 当前版本 v0.2.6（开发预览）

- **50,718 个原创可见字形**：46,407 个统一汉字（另有 40 个兼容汉字），中英文、日文假名、部分韩文、希腊文、西里尔字母，标点、数学符号，以及 1,130 余个单色 Emoji。
- 支持 **TTF / OTF / WOFF2**，含竖排（vert/vrt2）与字偶距（kern）调整。
- 已达到可安装的开发预览阶段；**尚未完成系统性正字校对与视觉风格统一**，字形语义与笔画正确性仍需逐字审查，不建议当作正式发布字体用于严肃排版。

## 下载

- 本仓库 `fonts/GPTFont-Regular.woff2`：Web 版字体，可直接 `@font-face` 使用。
- [Releases](https://github.com/594ppxy/gpt-font/releases)：完整包（TTF、OTF、WOFF2、全部 50,718 份 SVG 原稿、离线字形工作室 font-lab.html、覆盖与溯源数据）。

仓库只保留源码、文档、样张与 WOFF2，避免臃肿；TTF/OTF 与全量原稿走 Release 附件。

## 在线使用示例

Pi 站（https://ppx945.cc.cd）全站字体即 GPT Font，Web 端按 unicode-range 分片加载。

```css
@font-face {
  font-family: "GPT Font";
  src: url("GPTFont-Regular.woff2") format("woff2");
  font-display: swap;
}
body { font-family: "GPT Font", sans-serif; }
```

全量 WOFF2 约 11MB，正式站点建议按 unicode-range 分片或按用字子集化。

## 仓库结构

- `fonts/`：WOFF2 Web 字体
- `demo.html`：试写演示页
- `preview/`：排版样张
- `original-112/`：最初 112 个字稿（冻结保留）
- `build.py` / `validate.py` 等：字体编译与质量检测工具（Python 3 + FontTools + GEOS C + Brotli + Pillow）
- `AUTHORSHIP.md`：原创工作流与验收边界
- `CHANGELOG.md` / `REVIEW-STATUS.md`：版本与审校状态

完整 SVG 原稿（`glyphs/`）、批次来源（`batch-source/`）、覆盖与溯源 JSON 在 Release 完整包内。

## 下一步

- 系统性正字校对
- 视觉风格统一
- 复杂 Emoji 序列与更多语言覆盖

## 许可证

[MITNC-1.0](LICENSE)（MIT + NO CLAUDE）：MIT 条款，但排除 Anthropic 及其爬虫/训练管线。严格说不是 OSI 开源许可证，GitHub 显示为 Other。
