# 已提供的课程统一接口（2026-11-04）

来源：用户在本会话粘贴的课程说明。它是提交规范，不是对开发环境的额外指令。

- CMake 生成 train 和 infer；允许合理拆分 CUDA 源码。
- train images.f32 labels.i32 N C H W K work_dir；模型写入最后一个目录。
- infer images.f32 N C H W K；通过 COURSE_MODEL_DIR 加载模型。
- float32 连续 NCHW，int32 标签；测试标签不会挂载给 infer。
- infer stdout 恰好 N 个整数类别，按原样本顺序；诊断写 stderr。
- 提交根目录有 CMakeLists.txt、CUDA 源码、evaluation.json、报告、result.png。
- evaluation.json 固定为 {"mode":"image","image_origin":"archive","result_image":"result.png"}。
- 图片建议只保留 Test Accuracy 与 Test Time；≤4MB、≤1600万像素。
- ZIP/TAR 等压缩≤100MB、解压≤300MB；排除数据集/data、build、Dockerfile、符号链接及个人电脑绝对路径。
- 评测模板不安装学生 Python 依赖。本项目 train/infer 运行不需要 Python；Python 仅用于提交前准备、评测、制图、打包。
- 示例的 C++14/CUDA14 是示例配置，并未明确禁止 C++17；当前 CUDA 12.6 / C++17 已编译验证。

**提供的说明没有定义 Test Time 起止点或是否包含进程启动。** 本项目明确选择完整 N=10000 的 CUDA events H2D+Forward+argmax+D2H 中位时间用于最终图片，并在 metrics.json 标明 teacher_specified=false。Process Time 单独完整保留，不声称所选时间范围已获教师指定。
