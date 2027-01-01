# 岳飞 · 车船水轮测试 v1

Release 是窄轮十二叶版独立附加模组。将整个 Release 文件夹复制到文明 V 的 MODS 目录并改名为 YueFei Paddle Wheel (v 1)。启用原有 MPDLL、SuperPower、新宋王朝 - 岳飞 v6 和本附加模组。建议新开测试局，用 IGE 放置车船和飞虎战船对照。测试存档依赖本附加模组。

独立替换车船与飞虎战船的模型引用。飞虎战船只更换材质绑定，保留原动画。

每舷六个单排十二叶水轮，直径为原来的 1.75 倍。去除旧顶盖，每舷六段厚 1.5、高 7.6 的封闭护板沿用旧侧面 UV。七根横梁连接船体与外侧纵梁，轮轴有内外轴座。预览采用示意色，未模拟游戏水面和尾流。

## 验收

- 侧视连续移动多格，观察两侧各 6 个轮子，每轮 12 片桨叶，下缘应向船尾拨水。检查护板穿插、轮缘吃水和远景可见度。
- 普通移动每秒 1.5 圈，冲锋每秒 3 圈，停船减速半圈。沿用原版动作图，没有单独的起步动画。观察中途打断与待机切换是否跳帧。
- 每舷一个固定挂点使用 WAKE_TRAIL_SM_01。核对实际粒子偏移、大小和密度。镜头拉远检查性能。测试开火和沉没。
- 本地 SampleBone 验证只覆盖三个片段的旋转与轴心，不能验证游戏渲染和动作混合。

## 本机重建

PowerShell 7 执行 ./build.ps1 生成 Release。依赖本机 Firaxis x86 工具、NexusBuddy、游戏 Expansion2Models.fpk 和 fpk.py。路径在脚本顶部。work 是忽略的中间目录。Wheel.cs 使用当前版 Granny 的 32 位结构和车船专属顶点布局，不能直接套用飞虎战船。

## 深浅木纹十二叶

oak.py 生成 YF_Oak.dds，atlas.py 将船体和水轮打包到 YF_PaddleTeak.dds 的左右两侧，共用同一个材质组。飞虎战船独立引用 YF_FeihuTeak.dds，消除与 Unit Expansion 的同名贴图冲突。桨叶按 30° 深浅交错，相邻轮组初始角相差 10°。verify_panels.py 回读模型检查每片桨叶的纹理区和角度。游戏内需观察材质组渲染、远景亮度和水面遮挡。

预览需在 work 中按 Wheel.cs 的编译方式编译 Sample.cs，复制相同的 exe.config，并用 Sample.exe 加载 Release/YF_Teak12.gr2 的绝对路径。回到本目录运行 preview.py（NumPy、Numba、Pillow）。镜头跟随船身，示意水面不包含游戏粒子。
