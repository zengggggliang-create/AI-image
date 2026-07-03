# 扩散模型课堂分享 · 讲稿备注

总时长建议：18 分钟。15 页中，封面和章节幕封快速过，原理页稍微放慢。

## 01 · 封面（0:40）
开场说明：今天不只是介绍 Stable Diffusion 这个名字，而是回答三个问题：AI 生图为什么出现、扩散模型为什么成为主流、我们的工程如何把它变成一个本地工具。

## 02 · 路线图（0:50）
告诉听众全程分为六部分。强调“历史、原理、工程”三层递进，降低听众对公式的焦虑。

## 03 · 为什么需要 AI 生图（1:20）
从需求侧讲起：社媒、电商、课堂展示都需要大量图，而且不是一张最终图，而是快速试方向。再讲数据、算力、自然语言接口共同成熟，所以 AI 生图不是纯技术自嗨。

## 04 · 历史线索（1:20）
把生图放入更长历史：早期是程序化图形和渲染，规则由人写；深度学习后模型开始学习特征；VAE/GAN 是重要阶段；扩散模型在 2020 年后因为质量和稳定性成为主流。

## 05 · 技术路线幕封（0:25）
过渡：下面先比较几条路线，不然直接讲 diffusion 会显得像凭空出现。

## 06 · 四条生成路线（1:30）
VAE：清晰的潜空间，但图像容易模糊。GAN：图像锐利但训练不稳定。Autoregressive：概率建模清楚但慢。Diffusion：训练稳定、细节好、条件控制自然。重点不是贬低其他模型，而是说明 diffusion 解决了哪些痛点。

## 07 · 分布学习（1:10）
讲清“模型学的是什么”：不是记住图片，而是学习真实图像分布。无条件生成是 p(x)，文生图是 p(x | text)。这个概念是理解后面所有技术的钥匙。

## 08 · 扩散直觉（1:40）
用“先破坏，再复原”讲。前向过程不断加噪，把图片变成接近高斯噪声；反向过程由模型学习如何一步步去噪。生成时从噪声开始，因此每次 seed 不同会得到不同结果。

## 09 · DDPM 三句话（1:50）
只讲够用的数学。前向加噪 q 是固定过程；反向去噪 p 是模型学习的过程；实际训练常让网络预测噪声 ε。可以解释：如果模型知道当前图里哪些部分是噪声，就能把噪声减掉一点，重复多步后图像逐渐清晰。

## 10 · Stable Diffusion 幕封（0:25）
过渡：DDPM 解释了扩散模型怎么生成，但真正让它适合普通设备使用的是 Stable Diffusion 背后的 latent diffusion。

## 11 · Stable Diffusion 架构（1:50）
按组件讲：Prompt 进入 text encoder；U-Net 在 latent 空间反复预测噪声；cross-attention 让图像生成读到文本条件；scheduler 控制采样步伐；VAE decoder 把 latent 还原为图片。

## 12 · 为什么 latent 重要（1:20）
像素空间直接扩散计算量大。Stable Diffusion 先用 VAE 把图像压缩到 latent space，去噪发生在更小的空间里，再解码回像素。这就是“质量与成本折中”，也是本地部署的重要原因。

## 13 · 本工程如何落地（1:50）
结合代码讲：templates/index.html 收集输入；FastAPI 提供 /generate、/generate-more、/generate-final；build_cover_prompt 把业务字段整理成 prompt；AutoPipelineForText2Image 加载模型；MPS + float32 处理 Apple Silicon 稳定性；结果保存到 outputs。

## 14 · 一次生成请求（1:40）
按流程讲用户体验：填写需求 -> prompt 组装 -> 本地加载模型 -> 预览生成 -> 继续补图或高清成图。强调工程优化：先出 1 张预览降低等待成本，local_files_only 避免后台下载导致页面长时间卡住。

## 15 · 总结与 Q&A（0:50）
收束三点：AI 生图来自真实内容需求；扩散模型核心是逐步去噪；本工程做的是把模型能力产品化。最后可以邀请提问：大家更想问原理、效果，还是工程部署。

## 参考资料
- Goodfellow et al., Generative Adversarial Networks, 2014: https://arxiv.org/abs/1406.2661
- Sohl-Dickstein et al., Deep Unsupervised Learning using Nonequilibrium Thermodynamics, 2015: https://arxiv.org/abs/1503.03585
- Ho, Jain, Abbeel, Denoising Diffusion Probabilistic Models, 2020: https://arxiv.org/abs/2006.11239
- Radford et al., Learning Transferable Visual Models From Natural Language Supervision, 2021: https://arxiv.org/abs/2103.00020
- Rombach et al., High-Resolution Image Synthesis with Latent Diffusion Models, 2022: https://arxiv.org/abs/2112.10752
- Hugging Face Diffusers AutoPipelineForText2Image: https://huggingface.co/docs/diffusers/api/pipelines/auto_pipeline
- 本工程代码：/Users/Andrew/Desktop/AI-image/app.py 与 /Users/Andrew/Desktop/AI-image/templates/index.html
