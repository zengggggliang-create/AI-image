# AI 生图技术与 Stable Diffusion 讲解 PPT 叙事规划

## Audience
- 需要被清楚解释“AI 生图技术做了什么、为什么重要、Stable Diffusion 如何工作、这个工程如何落地”的老师、同学、项目评审或非算法背景听众

## Objective
- 用 1 套可讲解的 PPT，把 AI 生图技术背景、扩散模型核心思想、Stable Diffusion 的基础逻辑，以及本工程里的工程化实现讲清楚

## Narrative Arc
1. 先回答“AI 生图为什么值得讲”
2. 再解释“扩散模型到底在做什么”
3. 再说明“Stable Diffusion 为什么能落地、本地可部署”
4. 最后回到本工程，解释它如何把这些技术串成一个可运行产品

## Slide List
1. 封面：AI 生图技术与 Stable Diffusion
2. 背景：AI 生图为何快速兴起
3. 技术演进：从 GAN 到扩散模型
4. 扩散模型基础逻辑：前向加噪与反向去噪
5. Stable Diffusion 的核心组成
6. 一次文生图是如何完成的
7. 本工程如何落地这些技术
8. 工程优化与现实限制
9. 结果示例与总结

## Source Plan
- 技术背景：通用机器学习与生成模型常识
- Stable Diffusion：Rombach et al., High-Resolution Image Synthesis with Latent Diffusion Models (2022)
- 扩散模型：Ho et al., Denoising Diffusion Probabilistic Models (2020)
- 工程落地：当前项目代码 [app.py](/Users/Andrew/Desktop/AI-image/app.py) 与前端模板 [templates/index.html](/Users/Andrew/Desktop/AI-image/templates/index.html)
- 项目示例图：本地 `outputs/` 下已生成图片

## Visual System
- 16:9 横版
- 现代技术演示风格，米白底色 + 深石墨文字 + 橙绿点缀
- 标题字体偏现代无衬线，正文清晰可读
- 以卡片、流程图、模块图、示例图拼贴为主

## Asset Plan
- 使用本项目本地已生成图片作为案例素材
- 其余页面主要靠可编辑的 PowerPoint 形状、文本与流程图构建

## Editability Plan
- 所有标题、正文、流程图标签、模块名称、结论内容都使用可编辑文本框
- 所有结构元素使用 PowerPoint 原生形状
- 示例图作为图片插入
