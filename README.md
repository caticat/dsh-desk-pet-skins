# 大肥鱼桌宠 · 可选皮肤

供 [dsh-desk-pet](https://github.com/caticat/dsh-desk-pet) 按需下载。打开插件设置，在皮肤商店选择「下载并启用」。删除已启用的下载皮肤后会恢复默认的像素大肥鱼。

## 丰川祥子（小祥）

![小祥的 16 种姿态](previews/sakiko-16.png)

校服造型，16 种状态（插件 0.4.0 起支持全部动作）。非官方同人作品，使用 AI 辅助绘制，角色属于原权利人。本仓库不包含插件可执行代码。

## 添加或更新商店皮肤 · Contribute

1. 使用 [插件制作器和投稿功能](https://github.com/caticat/dsh-desk-pet/blob/master/COMMUNITY.md) 导出投稿包。向 main 提交单个 ID 目录，含 manifest.json 和引用的图片。请勿提交目录索引或预览图。
2. 填写双语名称和简介、GitHub 用户名、作者名、分类、标签、分发授权和权利确认。更新须由原投稿账号递增版本。可选 speech 包含 zh、en 两组纯文本，每个事件最多 32 个 UTF-16 单元。图片画布必须统一，单帧边长不超过 2048。单图 4 MiB，整包 32 MiB。
3. 维护者检查 Review skin 结果及附件中的动作图与 speech.json，核实权利和风格后合并。Publish catalog 自动生成缩略图并把目录锁定到素材提交。成功后手动刷新商店即可。发布失败可在 Actions 重新运行。

Open one PR per skin against main. Only include the ID folder with its manifest and referenced artwork. The GitHub login must match the contributor. Updates require the original account and a higher x.y.z version. Include bilingual names and descriptions, author, category, tags, license and permission confirmation. Optional bilingual speech is reviewed with the artwork.

Maintainers should check the review artifact and redistribution rights before merging. The main workflow rebuilds the catalog and previews. Local checks use Python 3.13 with Pillow 13.0.0. Run `python test_catalog.py` for tests or `python catalog.py` to rebuild from committed assets.

## Timeline review / 时间轴审核

For 2.0 timelines set minPluginVersion to 2.0.0. Check the PR artifact for alignment.txt, the pose grid, the animated GIF contact sheet and speech.json. Check timing in the plugin as well. The published catalog exposes minimum version and preview availability.

动作序列需要插件 2.0.0。审核时请检查姿态总览、GIF 轮播、台词和位置检查报告。高度或基线变化可能来自角色主动移动，请结合实际动作判断。轮播使用每个姿态的首帧，实际时间轴请在插件内播放。

2.1.0 支持可选的 rising（上升）、falling（下落）和 landing（着陆）。缺省分别使用 grabbed、grabbed、idle-calm。为兼容旧客户端，预览图仍沿用 -16.png 文件名。

Since 2.1.0, rising and falling default to grabbed, and landing defaults to idle-calm. Preview grids retain the legacy filename.

审核报告会比较轻松输出与高压输出的第一帧。若两者相同，请检查关闭动画时能否辨别状态。提示不阻止投稿。

公开分发前请分别核对原画、角色设计、品牌标识的授权范围。可二创、可下载或没有标注版权均不足以单独确认可打包再分发。未确认的素材只在本地 drafts 目录保存，不进入商店目录。
