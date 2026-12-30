# 莱蒂西娅的堕落 · 简中补丁

为 **Corruption of Laetitia**（RPG Maker VX Ace / RGSS3）制作。覆盖剧情、选项、任务、物品、技能、战斗与战棋界面、教程、8 本书和 19 个图鉴条目。本作含成人内容，译稿涉及剧情剧透，仅供成年人查阅。

## 构建并安装

1. 准备英文原版。把游戏中的 `Data/`、`Credits/` 和 `Game.ini` 复制到仓库的 `.local/original/`，例如 `.local/original/Data/Scripts.rvdata2`。不要用已打补丁的文件作输入。请另存一份原版用于还原。
2. 在仓库根目录运行以下命令，只需 Python 3.11 标准库：

   ```sh
   python -X utf8 Localization/build.py
   ```

3. 退出游戏，备份存档。将 `.local/简体中文补丁.zip` 解压到含 `Game.exe` 的目录，合并同名文件夹并覆盖对应文件，**不要删除整个 Data 目录**。
4. 双击 `Game.exe`。标题画面保留英文标志，下方应出现中文游戏名和菜单。游戏使用系统中文字体，优先使用微软雅黑。

还原时，把备份的 `Data/`、`Credits/` 和 `Game.ini` 合并回游戏目录。旧英文存档可自动适配默认姓名、称号、地图文字和战棋单位名；首次读取后建议另存到空栏位，保留原来的 `SaveXX.rvdata2`。

## 校改译稿

[分组译稿](Localization/zh) 每行以起始编号开头，后续条目用 `|` 分隔。`staff.txt` 是独立的制作人员名单。书页、图鉴及界面在 [books.rb](Localization/books.rb)、[bestiary.rb](Localization/bestiary.rb)、[ui.rb](Localization/ui.rb) 和 [rgss.py](Localization/rgss.py) 中。[saves.rb](Localization/saves.rb) 处理存档适配。

保留 `@3`（角色名）、`$71`（变量）、`#14`（颜色）、`%577`（图标）、`￥`（货币单位）和 `¦`（换行）等控制符。构建在 `.local/work/` 生成原文索引及临时数据，压缩包只包含有变化的游戏文件。

## 许可

汉化新增内容采用 [MITNC-1.0](LICENSE)。游戏由 Motenai Moyjo（Kayako/Rin）制作；素材和原有脚本归各自权利人所有，详见[制作人员名单](Localization/zh/staff.txt)。原版数据、存档和生成的游戏补丁仅在本地使用，不纳入版本库。
