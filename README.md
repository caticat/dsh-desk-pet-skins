# 大肥鱼桌宠 · 可选皮肤

供 [dsh-desk-pet](https://github.com/caticat/dsh-desk-pet) 按需下载。打开插件设置，在皮肤商店选择「下载并启用」。删除已启用的下载皮肤后会恢复默认的像素大肥鱼。

## 丰川祥子（小祥）

<img src="sakiko/idle-calm.png" width="128" alt="idle-calm" /> <img src="sakiko/idle-full.png" width="128" alt="idle-full" /> <img src="sakiko/idle-anxious.png" width="128" alt="idle-anxious" /> <img src="sakiko/idle-critical.png" width="128" alt="idle-critical" /> <img src="sakiko/thinking.png" width="128" alt="thinking" /> <img src="sakiko/working-calm.png" width="128" alt="working-calm" /> <img src="sakiko/working-stressed.png" width="128" alt="working-stressed" /> <img src="sakiko/waiting.png" width="128" alt="waiting" /> <img src="sakiko/grabbed.png" width="128" alt="grabbed" /> 

校服造型，九种状态。非官方同人作品，使用 AI 辅助绘制，角色属于原权利人。本仓库不包含插件可执行代码。
## 添加或更新商店皮肤

1. 在仓库根目录创建 `<id>/manifest.json` 和九种姿态的素材，参考 `sakiko/`。更新已有皮肤时递增 version。先提交素材，目录会锁定到这次提交。
2. 在 `previews/<id>.png` 放一张小于等于 128 KiB 的 PNG 缩略图。运行 `node build-catalog.mjs`，生成含缩略图的目录。
3. 提交缩略图和 `catalog.json`，推送到 main。插件 0.3.0 起，在「皮肤商店」点击「刷新」即可发现更新，无需重新发布插件。

离线导入时只需选择一套皮肤的文件夹，或将其压缩成单独的 ZIP。请保留相对路径。
