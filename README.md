# 万象收藏 · 星布谷地 WIKI

《星布谷地》玩家自制的非官方图鉴站，与游戏开发商和发行商无关。线上地址：https://lixphilosophy.github.io/petit-planet/

- **友邻图鉴**：公测可邀请入住的友邻，含喜爱礼物、相遇与入住条件、专属菜谱与挚友服、友邻能力、故事、信件与纪念奖励。
- **菜肴图鉴**：全部 157 道料理，可按类型、难度、原料、料理特效、厨具、材料品质、星系风味、原料数量筛选，支持多种排序。
- 生物、家具、植物图鉴即将上线。

单文件静态页，`index.html` 由模板和数据生成，直接用浏览器打开或部署到 GitHub Pages 即可。

## 目录

```
src/template.html        页面模板（样式 + 脚本），占位符 __DATA__ / __NB__ / __REV__
data/recipes.json        菜肴数据（scripts/build_data.py 生成）
data/neighbors.json      友邻数据（scripts/build_neighbors.py 生成）
data/neighbors_extra.json 手动补充的友邻资料（自我介绍、好感/反感类别、故事标题）
assets/dishes/           菜肴图标
assets/neighbors/        友邻头像与立绘
assets/items/            礼物、挚友服图标
assets/fonts/            HarmonyOS Sans SC Bold 及其许可协议
```

## 重新生成

```
python3 scripts/build_data.py cooking.json data/recipes.json              # 更新菜肴数据
python3 scripts/build_neighbors.py neighbors.json data/neighbors.json     # 更新友邻数据
python3 scripts/build.py                                                  # 生成 index.html
```

## 版权

© 米哈游版权所有。本站使用的《星布谷地》游戏素材（图标、头像、立绘等）权利归米哈游所有，其他内容的相关权利归各自所有者享有。数据以游戏内为准。

字体使用 HarmonyOS Sans SC，版权归华为终端有限公司所有，依 [HarmonyOS Sans Fonts License Agreement](assets/fonts/LICENSE.txt) 以未修改形式分发。
