---
# EXEMPLO: apague este arquivo ou substitua pelo seu post.
title: "Deep Residual Learning for Image Recognition"
authors: [Kaiming He, Xiangyu Zhang, Shaoqing Ren, Jian Sun]
venue: CVPR 2016
link: https://arxiv.org/abs/1512.03385
tldr: Identity shortcuts let networks learn residuals, making very deep models trainable.
---

## Summary

The paper starts from an observation: adding layers to a plain network can make *training*
error worse. This is not overfitting but an optimization problem, which the authors call
degradation.

Their fix is to let a block of layers learn a residual `F(x)` and output `F(x) + x`
through an identity shortcut. If the best thing a block can do is nothing, it only has to
push its weights towards zero. The shortcut adds no parameters, and bottleneck blocks keep
very deep models affordable.

With this design they trained a 152-layer network on ImageNet, and an ensemble won first
place in the ILSVRC 2015 classification task.

## Analysis

- **Why it matters:** few ideas are this simple and this widely adopted. Residual
  connections are now part of almost every deep architecture, including Transformers.
- **What I want to revisit:** the later view of residual networks as ensembles of
  relatively shallow paths, and how it fits with the degradation argument.
