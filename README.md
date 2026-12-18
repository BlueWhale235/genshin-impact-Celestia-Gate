# Celestia Gate · 云上之门

我用 Blender 和 Python 做了《原神》登录界面里从云海一路走到开门的那两分钟。

玩游戏的时候，我一般都是等门一出来就点进去。自己做了一遍，才发现最难对上的地方，有不少都在门出现之前。镜头一直在往前走，脚下的石板要一块接一块升起来，远处的柱子和廊桥还得在下一轮循环时接得上。单看一张图很难发现问题，连起来放，一块石板早抬了一点就能看出来。

折腾到第 72 版，前前后后用了 **6 个 ChatGPT Plus 账号，花了 3 亿多 token**。我把这一版的 Blender 工程、生成场景的 Python 脚本和用到的素材一起放在这里。想看看门是怎么拼起来的，可以直接拖时间轴。想换一条路、调一下云的位置，也可以从源码改起。

## 现在做到了哪一步

我已经导出了一版 **120 秒、1920 × 1080、30 fps** 的带声音预览，完整跑完了云海循环、铺路、门体组装、闭门和开门进入。仓库里没放 MP4 和逐帧图片，下面有我导出这版视频用的命令。

打开 [Celestiacity72.blend](Celestiacity72.blend) 后，可以先看这几个位置。工程保存时停在第 3559 帧，想从头看就跳回第 1 帧。

| 帧号 | 我会留意的地方 |
| --- | --- |
| 1714 → 1715 | 第一轮循环交界处，盯着脚下的石板和远处的廊桥看 |
| 3361–3600 | 最后 8 秒，适合单独预览从铺路到进门的过程 |
| 3399 | 门体开始出现 |
| 3584 | 进入门内时的蓝白色亮带 |

## 还原度有多高？

我给自己定的目标是**整段还原置信度达到 95%，并通过独立复核**。目前 v72 还没有完成这轮复核，我给不出一个有依据的整体百分比。原生 4K 成片也还没开始渲染。

我用高清录屏对建筑、光影、路面纹样和门体细节，高清录屏没覆盖的部分再用另一段视频核对流程和时序。比较时先对齐镜头位置和动作阶段，忽略登录界面的遮挡。

最近一次完整的固定抽样在 **v71**。我取了 33 组原生 4K 样本，下面是各组的多尺度结构相似度均分，满分 100。这个分数衡量抽样画面的结构差异，不能直接换算成整段动画的还原置信度。

| 动作阶段 | 样本数 | 全景 | 门体区域 |
| --- | ---: | ---: | ---: |
| 镜头推进 | 8 | 84.56 | — |
| 门体组装 | 7 | 85.99 | 79.91 |
| 闭门 | 7 | 86.78 | 86.25 |
| 开门进入 | 10 | 90.53 | 89.46 |

位置检查通过了 49/50 项，宽度通过了 24/25 项。各组画面均分都没到 95，独立复核也没通过。差距最大的是门体组装。暂停看第 3426 帧，门缝和拱肩的阴影还对不上。再往后看，右侧花柱的明暗、远云和左侧廊桥也有差别。

到了 **v72**，我修了窄石条倒角过大造成的网格反折。复查了铺装和承台上约 803 万个顶面三角形，在检查范围内没再发现反折或相邻板件顶面重叠。跑完 3600 帧、检查了 817 个动画构件后，201 对重复路板的相位一致，门座也没有漂移。接下来我还想继续调石板升起的先后顺序、门框的光影和进门时那道亮带。

## 怎么导出 MP4

我用的是 Windows、Blender 5.3.1 和 Cycles。以下命令都在仓库根目录的 PowerShell 里运行。先装好 Git LFS、Python 3 和带有 libx264 的 FFmpeg，确保终端能找到 `ffmpeg` 和 `ffprobe`。如果只想打开工程看场景，拉取 LFS 文件后直接用 Blender 打开就行。

### 1. 准备工程

把 Blender 解压到 `work/blender-5.3.1-windows-x64/`，让 [hd_review.py](World/hd_review.py) 能找到里面的 `blender.exe`。已经装过 Blender 的话，也可以把脚本开头的变量 `b` 改成自己的可执行文件路径。

```powershell
git lfs install --local
git lfs pull
python -m pip install -r requirements.txt
New-Item -ItemType Directory -Force -Path .\work\hd72 | Out-Null
ffmpeg -version
ffprobe -version
```

我这次渲染的 PNG 序列占了约 21 GiB，建议给缓存和视频留出至少 25 GiB 可用空间。

### 2. 渲染并合成

第一次跑可以先看最后 8 秒，确认光影、音画同步和输出路径都没问题。

```powershell
python -u .\World\hd_review.py tail
```

完整两分钟只需要下面这一行。可以直接跑，也可以接着上面的 8 秒继续，已经生成并通过检查的帧会复用。

```powershell
python -u .\World\hd_review.py full
```

脚本会调用 Blender 逐帧渲染，再用 FFmpeg 把图片和 [Chimes.wav](World/Chimes.wav) 合成 H.264 + AAC 视频。最后会核对帧数、时长、分辨率和音轨，并把整段视频解码一遍检查错误。

| 输出 | 路径 |
| --- | --- |
| 最后 8 秒 | `out/Celestia-72-Gate-8s-1080p.mp4` |
| 完整两分钟 | `out/Celestia-72-Preview-120s-1080p.mp4` |
| 逐帧图片 | `work/hd72/0001.png` 至 `3600.png` |

**修改工程后重新渲染前，先把旧的 `work/hd72/` 和 `out/` 改名备份，再建一个空的 `work/hd72/`。** 脚本会检查工程和渲染设置的哈希值，遇到同名 MP4 会直接校验已有文件。分开保存能避免混用两个版本的结果。

### 3. 已有 3600 帧，只想重新编码

如果只是想换个码率或音轨，我会跳过 Blender，直接运行这段命令。它会另存为 `reencode.mp4`，保留原来的预览。

```powershell
New-Item -ItemType Directory -Force -Path .\out | Out-Null
ffmpeg -n -framerate 30 -start_number 1 -i "work/hd72/%04d.png" `
  -i "World/Chimes.wav" -map 0:v:0 -map 1:a:0 -t 120 `
  -vf "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p" `
  -c:v libx264 -crf 14 -preset fast -g 60 `
  -colorspace bt709 -color_trc bt709 -color_primaries bt709 `
  -c:a aac -ar 48000 -b:a 320k -movflags +faststart "out/reencode.mp4"
```

## 想改场景，从哪里下手？

| 想改的内容 | 我会先打开的脚本 |
| --- | --- |
| 场景组装、时间轴、资源打包 | [stage.py](World/stage.py) |
| 镜头和路线 | [dolly.py](World/dolly.py) · [ribbon.py](World/ribbon.py) |
| 石板升降、路面花纹 | [causeway.py](World/causeway.py) · [marquetry.py](World/marquetry.py) |
| 石柱、廊桥、远城 | [spires.py](World/spires.py) · [arcade.py](World/arcade.py) · [skyline.py](World/skyline.py) |
| 云海和流云 | [nimbus.py](World/nimbus.py) · [zephyr.py](World/zephyr.py) |
| 门体、材质和光效 | [portal.py](World/portal.py) · [doorlight.py](World/doorlight.py) · [optics.py](World/optics.py) |

改完 Python 后，我会先生成一个新工程，保留原来的 v72。这里用的是 Blender 自带的 Python。

```powershell
$env:PACK = "1"
$env:PROJECT = "Celestia-custom.blend"
& ".\work\blender-5.3.1-windows-x64\blender.exe" -b --factory-startup --python-exit-code 1 -P .\World\stage.py
```

要把新工程导出成视频，记得把 [hd_review.py](World/hd_review.py) 开头的 `scene` 改成 `root/'Celestia-custom.blend'`，再按上面的步骤准备新缓存并渲染。

---

这是我个人做的《原神》同人练习，与官方无关。工程里的音轨取自参考录屏，相关素材的权利归原权利人所有。请在转载或另作他用前自行确认授权。
