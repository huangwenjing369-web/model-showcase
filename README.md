# 模型展示 · model-showcase

把 Blender 模型的成形、上色和转台展示做成带音效的横版 MP4。技能在独立的 Blender 窗口里录制视口，按每帧的模型位置合成多个彩色光标。用成品模型重演制作过程时，光标动作是动画效果，不能据此判断实际参与制作的人数。

[技能入口](SKILL.md) · [运行与验收](references/workflow.md) · [分镜参考](assets/review.jpg)

## 在另一台 Windows 电脑上安装

先用有权访问此仓库的 GitHub 账号登录 Git。在 PowerShell 中运行下列命令。已有同名技能时，Git 会保留原目录并停止克隆。

```powershell
$root = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$skill = Join-Path $root 'skills/model-showcase'
git clone https://github.com/huangwenjing369-web/model-showcase.git $skill
```

重新打开 Codex，在新会话里引用 `$model-showcase`，并附上模型文件及所需贴图。可以这样说：

> 用 $model-showcase 把这个 .blend 做成 15 秒横版视频。从正方形开始捏形，保留 Blender 界面，最后绕成品转一圈。

## 运行依赖

- 已验证的环境包括 Windows、Blender 4.3.1、Python 3.11、FFmpeg 和 Codex 内置浏览器。FFmpeg 也可通过 Python 的 `imageio-ffmpeg` 提供。
- 多光标引擎需单独准备。使用 [swarm-cursors 固定版本](https://github.com/DhvanilPatel/swarm-cursors/tree/eef4b5e38dcfe30064d5272d8ce5ee738d855f80) 下的 `swarm-rebuild/swarm.js`，将 `SWARM_JS` 设为该文件的绝对路径，或放在 `~/.codex/tools/DhvanilPatel/swarm-cursors/swarm-rebuild/swarm.js`。脚本会核对文件的 SHA-256。
- 使用新任务目录保存输出，预留数 GB 临时空间。通用模板需要根据模型的部件、形态和镜头调整时间表。具体命令见[工作流程](references/workflow.md)。

## 文件说明

| 路径 | 用途 |
| --- | --- |
| [SKILL.md](SKILL.md) 与 [agents/openai.yaml](agents/openai.yaml) | 技能说明、显示名称和默认提示 |
| [scripts/job.py](scripts/job.py) | 创建任务、检查帧、生成光标层及合成视频 |
| [scripts/capture.py](scripts/capture.py) | 通用 Blender 视口模板 |
| [scripts/daisy](scripts/daisy) | 原始 Daisy 工程专用模板 |
| [scripts/cursor.html](scripts/cursor.html) 与 [scripts/panel.html](scripts/panel.html) | 本地光标轨迹和音效生成页面 |
| [assets](assets) | 供本地对照的 Daisy 样片及分镜，未包含 Blender 模型 |
