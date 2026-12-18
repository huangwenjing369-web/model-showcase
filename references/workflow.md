# 运行与验收

## 环境与输入

Windows 上验证过 Blender 4.3.1、Python 3.11、FFmpeg 和 Codex 内置浏览器。脚本使用 Python 标准库，找不到 ffmpeg 时用 imageio-ffmpeg。可在独立环境中安装该包。预留几 GB 临时空间。以下 PowerShell 示例从技能根目录开始，替换输入路径和可执行文件路径。优先用实际探测到的版本。

```powershell
$kit = (Resolve-Path .\scripts).Path
$source = (Resolve-Path '模型.blend').Path
$work = Join-Path $env:TEMP ('showcase-' + [guid]::NewGuid())
$bl = 'C:\Program Files\Blender Foundation\Blender 4.3\blender.exe'
$py = (uv python find 3.11)
& $py "$kit\job.py" init $source $work
Set-Location -LiteralPath $work
```

原始 Daisy 专用模式只需在 init 命令末尾增加 `--daisy`。脚本检查源文件指纹。项目有修改时先用通用模式，或在任务目录按实际对象改写 [动画模板](../scripts/daisy/motion.py) 与 [视口模板](../scripts/daisy/viewport.py)。原始工程留在原处，方便解析相对贴图。新进程仅在内存中改场景。不要在已打开的 Blender 工作窗口执行捕获脚本，批处理会在完成时退出自身进程。

引擎来自 [DhvanilPatel/swarm-cursors](https://github.com/DhvanilPatel/swarm-cursors/tree/eef4b5e38dcfe30064d5272d8ce5ee738d855f80)，实测版本 1.2.0。技能包不再分发扩展代码。默认检查 ~/.codex/tools/DhvanilPatel/swarm-cursors/swarm-rebuild/swarm.js，或将环境变量 SWARM_JS 指向相同版本的 swarm.js。缺失时可按用户授权从该固定提交获取，核对 SHA-256 与 job.py 中的 PIN。不要关闭校验。网页扩展不是 Blender 插件，任务中的 cursor.html 直接使用原引擎，不需要安装浏览器扩展。更换引擎版本时先复核其接口、来源及使用条件。

## 预演

先用 Blender 后台读取场景清单，确认哪个场景和视图层包含目标。检查依赖是否打包。多场景、实例或复杂材质必要时另存独立工作副本。默认模板将当前帧可见的网格、曲面、文字和曲线转为独立显示网格，适合分件静态模型。对于单个合并网格，先在副本中按实际结构、材质或松散块拆分，必要时用形态键或修改器分阶段展示。已有骨骼动画、几何节点实例、模拟缓存或程序着色需要另写相应的取样或烘焙步骤。避免将整件成品一次缩放当成完整制作过程。

通用模式可直接运行预览。

```powershell
& $bl -M --factory-startup --disable-autoexec $source -P .\capture.py -- proof
```

原始 Daisy 模式用以下两条命令代替上面的通用预览。

```powershell
& $bl -b --factory-startup --disable-autoexec $source --python-exit-code 1 -P .\motion.py
& $bl -M --factory-startup --disable-autoexec .\Daisy_Process.blend -P .\viewport.py -- proof
```

告知用户会短暂打开独立的 Blender 窗口，保持窗口最大化，工作期间不切换工作区、不调整分栏。查看 proof 内的预览及 viewport-error.log。正式捕获复用对应模式的窗口命令，把 proof 改成 full。脚本仅在新的输出目录中写入。重试时用新的任务目录或保留旧版并另命名，避免混入以前的帧。

### 新模型调度

通用预览会生成 schedule.json，按部件尺寸提供草案。检查它并在工作目录写 plan.json，人工给相关部件安排同一批次。下例名称仅演示格式。每个对象的两个数字为开始帧和上色帧。使用实际对象名称，避免误收背景地板、参考模型或文字。

```json
{
  "exclude": ["Ground"],
  "front": 0,
  "elevation": 8,
  "distance": 0.78,
  "flat": true,
  "cull": true,
  "color": "TEXTURE",
  "timing": {"Body": [1, 170], "Sleeve.L": [38, 215], "Sleeve.R": [42, 215], "Pin": [338, 361]}
}
```

### 方块塑形与片尾渲染

通用模板和专用预设均需先核对这两段。若模板只做部件缩放或平涂展示，在任务副本中补齐下列动作后再批量输出。

1. 首帧只显示一个正对镜头的立方体，正面宽高相等。利用细分网格、顶点插值或形态键连续捏出主体，角色可从头部开始。先收圆边角，再拉出主要比例，最后塑造局部特征。光标跟随变形区域，切换拓扑前后对齐轮廓与镜头。抽查首帧、收角、拉伸、主体成形四个阶段。
2. 在转台开始前淡出光标，平滑过渡到柔光、材质高光和接触阴影。保留完整界面，固定曝光，检查正面、侧面、背面和最后停顿，避免过曝、阴影漂移或遮挡。用这一效果完成整圈展示。将两段计入目标总时长。

默认沿用工程中的背面剔除和平涂偏好。反向外壳描边遮脸时检查 cull，薄片消失时检查法线。手绘使用 TEXTURE 和 FLAT，纯材质色可改用 MATERIAL。第一件主体从第 1 帧出现。白模阶段先读体块，约第 161 帧启用材质。第 420 到 497 帧环绕一圈。物体太小时减小 distance，宽模型要在旋转过程中检查横版画面边缘。重要动作安排局部推近时，同时更新视口投影，不能单独平移录屏。

## 多光标制作与导出

```powershell
& $py .\job.py prepare
& $py .\job.py serve
```

prepare 检查全部 504 张 PNG、JSON、窗口及分栏尺寸。发生尺寸跳变时按原尺寸重录异常段，不能只改截图而不更新坐标。serve 是前台命令，保留运行会话并读取本次 url.txt。只监听 127.0.0.1，在 Codex 内置浏览器打开该地址，点击“生成光标轨迹”，等到显示“完成 · 504 帧 · 12 个光标 · 立体声”。关闭本次标签，确认服务退出。服务收到音轨就退出，最长等待 600 秒。中断时在工作目录创建 stop.flag 并收取进程退出结果。勿关闭用户其他进程。

通用模板的 focus 按正在出现或上色的部件排列，Daisy 专用版本另有五官、衣服、发束和耳机定位。画面内容来自 Blender 截图。浏览器只生成透明光标与音轨。检查 layers/c0001.png 到 c0469.png 和 fx.pcm。结尾无光标是预期行为。光标和音效以 36 fps 为内部时间基准。编码时将 504 帧动作和 24 帧停留一起映射到目标时长，同步调整声音速度。无需单独改录制页的时钟。

### 时长与横版交付

仅制作一份横版 MP4。开始前将 Blender 窗口最大化并确认宽大于高。未指定秒数时，按动作数量与可读性灵活选时长，含片尾最多 20 秒。以下命令任选一条。直接 encode 时会按调度表复杂度自动确定时长。需要按内容微调或用户明确指定秒数时用 --seconds，接受小数。用户指定的具体时长优先，即使超过 20 秒也照做。用户只给上限时选取不超过该上限的时长。

```powershell
& $py .\job.py encode
& $py .\job.py encode --seconds 8.5
& $py .\job.py encode --seconds 22
```

极短或较长的视频要重新检查分段节奏，按需要合并次要操作或增加动作采样。避免直接截掉成品展示。检查 Showcase.mp4 和仅作内部核对的 Showcase.jpg 抽帧图。FFmpeg 拒绝覆盖同名输出并检查解码。用 FFmpeg 或 ffprobe 核对横向分辨率、H.264、AAC、音画同步和实际总时长。若有误差，按输出帧率和音频采样精度校正。未指定时长的成片不可超过 20 秒。把验证通过的横版 MP4 复制到用户工作目录，不额外输出其他比例。
