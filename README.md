# 万象收藏 · 星布谷地 WIKI

《星布谷地》玩家自制的非官方图鉴站，与游戏开发商和发行商无关。线上地址：https://lixphilosophy.github.io/petit-planet/

- **友邻图鉴**：公测可邀请入住的友邻，含喜爱礼物、相遇与入住条件、专属菜谱与挚友服、友邻能力、故事、信件与纪念奖励。
- **菜肴图鉴**：全部 157 道料理，可按类型、难度、原料、料理特效、厨具、材料品质、星系风味、原料数量筛选，支持多种排序。
- **星海图鉴**：禾夏H83区、塔法T31区、沐雪季·禾夏H84区的星海地图，标出每座星屿、星门和空间站；列出每座星屿能采集和遇到的生物、开放条件，以及各区可初次偶遇的友邻。
- **家具图鉴**：全部 953 件家具，可按类型、分类、获取方式、套组、颜色、材质、能否制作筛选；详情里有尺寸、制作材料和同套组家具。
- **植物图鉴**：全部 202 种植物（花卉、作物、环境植物、采集），可按类型、品质、地区、花种筛选；详情里有种植信息、培育方式、同花种或同作物的其他形态。
- **服饰图鉴**：756 件服饰（含发型、瞳型、眉毛、工具外观），可按类型、分类、品质、风格、获取方式、套组、颜色、材质筛选；详情里有收藏积分、价格、同款友邻尺码、同套组服饰和集齐奖励。

单文件静态页，`index.html` 由模板和数据生成，直接用浏览器打开或部署到 GitHub Pages 即可。

## 目录

```
src/template.html        页面模板（样式 + 脚本），占位符 __DATA__ / __NB__ / __SS__ / __FUR__ / __PL__ / __CR__ / __CL__ / __REV__
data/ 下的每个 JSON 就是该类资料唯一维护的一份：新增或修正直接改这份文件。生成脚本只用来从外部资料导入，重新生成时会保留文件里已有的手动内容。

data/recipes.json        菜肴数据（scripts/build_data.py 生成）
data/neighbors.json      友邻数据（scripts/build_neighbors.py 生成）
data/starsea.json        星海数据（scripts/build_starsea.py 生成）
data/furniture.json      家具数据（scripts/build_furniture.py 生成）
data/plants.json         植物数据（scripts/build_plants.py 生成）
data/plant_stages.json   作物、花卉各有哪些生长阶段图标（build_plants.py 读取）
data/creatures.json      生物数据（scripts/build_creatures.py 生成）
data/clothing.json       服饰数据（scripts/build_clothing.py 生成）
data/starsea_map.json    星海地图点位：星屿、星门、空间站坐标
data/starsea_h84.json    沐雪季·禾夏H84区：从多个资料站收集、核对后整理的星屿数据（来源写在文件的 _sources 里）
docs/starsea-map-data.md 每张星海地图需要收集的数据清单
assets/dishes/           菜肴图标
assets/neighbors/        友邻头像与立绘
assets/items/            礼物、挚友服图标
assets/furniture/        家具图标
assets/clothing/         服饰图标
assets/materials/        家具制作材料图标
assets/stages/           作物、花卉、环境植物的生长阶段图标（来自 petitplanet.wiki）
assets/fonts/            HarmonyOS Sans SC Bold 及其许可协议
assets/species/          生物、植物图标（生物、植物、星海图鉴共用）
assets/starsea/          星海地图底图、背景、星星、星屿/星门/空间站图标
data/starsea/            星海地图陆地轮廓蒙版
docs/starsea-map-style.md 星海地图样式说明
```

## 重新生成

```
python3 scripts/build_data.py cooking.json data/recipes.json              # 更新菜肴数据
python3 scripts/build_neighbors.py neighbors.json data/neighbors.json     # 更新友邻数据
python3 scripts/build_starsea.py starsea.json data/starsea.json           # 更新星海数据
python3 scripts/build_furniture.py furniture.json furniture-sets.json data/furniture.json  # 更新家具数据
python3 scripts/build_plants.py species.json materials.json data/plants.json  # 更新植物数据
python3 scripts/build_creatures.py bw_creatures.json species.json data/creatures.json  # 更新生物数据
python3 scripts/build_clothing.py bw_clothing.json mumu_outfits.json data/clothing.json  # 更新服饰数据
python3 scripts/render_starsea.py                                         # 重新绘制星海地图（样式见 docs/starsea-map-style.md）
python3 scripts/build.py                                                  # 生成 index.html
```

## 版权

© 米哈游版权所有。本站使用的《星布谷地》游戏素材（图标、头像、立绘等）权利归米哈游所有，其他内容的相关权利归各自所有者享有。数据以游戏内为准。

字体使用 HarmonyOS Sans SC，版权归华为终端有限公司所有，依 [HarmonyOS Sans Fonts License Agreement](assets/fonts/LICENSE.txt) 以未修改形式分发。
