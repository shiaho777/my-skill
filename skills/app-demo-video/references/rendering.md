# 渲染配置

[render.py](../scripts/render.py) 接收 JSON 和实际录屏片段，输出 1920×1080、30 fps 的 H.264 静音 MP4。它负责合成品牌片头、真实录屏、说明栏和章节。取舍镜头、重录和快剪在编排素材时完成。

需要 Python 3.9+、Pillow 9.1+，以及带 H.264 编码器的 FFmpeg。可用 PATH 上的 FFmpeg、`--ffmpeg` 指定的程序，或 Python 环境中的 `imageio-ffmpeg`。用相对技能目录的路径运行脚本。

```bash
python3 scripts/render.py /path/to/manifest.json /path/to/preview.mp4 --preview
python3 scripts/render.py /path/to/manifest.json /path/to/final.mp4
```

预览会渲染片头和第一段最多四秒。默认保留现有输出，用新文件名保存。明确要替换时可加 `--overwrite`。

## 示例 JSON

```json
{
  "name": "Field Journal 1.4",
  "description": "在手机上记录路线、照片和实地观察",
  "link": "https://example.com/field-journal",
  "icon": "assets/icon.png",
  "layout": "auto",
  "intro_chapter": "片头",
  "scenes": [
    {
      "clip": "takes/01-welcome.mp4",
      "start": 0.8,
      "end": 8.2,
      "chapter": "首次启动",
      "title": "选择界面语言",
      "note": "选择中文，再点继续进入导览。"
    },
    {
      "clip": "takes/02-create.mp4",
      "chapter": "记录观察",
      "title": "新增一条观察",
      "note": "填写名称并保存，首页会出现这条记录。"
    }
  ]
}
```

- 素材与字体的相对路径以 JSON 所在目录为准。PNG 图标可带透明背景。链接使用已核实的仓库、官网或官方产品页面。
- `start` 与 `end` 以秒为单位。缺省时从素材开头播到末尾。同一段录屏可按不同时间段多次引用，用于剪掉等待。相邻同名场景归入同一 MP4 章节。
- `layout` 可为 `auto`、`portrait` 或 `wide`。自动模式按首段方向选择手机竖屏或宽窗口布局，每段保留源比例。混用方向时先预览排版。
- 可指定 `font`、`bold_font` 路径和 TTC 的 `font_index`、`bold_index`。如果项目有自己的字体，优先使用。中日韩等语言使用覆盖相应文字的字体，并检查标点和缺字。需要复杂文字排版时使用带 libraqm 的 Pillow，并按实际字形复看。
- 交付前播放前五秒和章节交界，确认第一帧的片头完整出现、品牌移动到右侧后固定、正文起点正确。完整解码可用 `ffmpeg -v error -xerror -i final.mp4 -map 0:v:0 -f null -`。在播放器或媒体检查工具里再核对 MP4 章节和音轨。
