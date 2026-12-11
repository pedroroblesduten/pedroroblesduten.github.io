---
# EXEMPLO: apague este arquivo ou substitua pelo seu post.
title: "Attention Is All You Need"
authors: [Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin]
venue: NeurIPS 2017
link: https://arxiv.org/abs/1706.03762
tldr: Drops recurrence entirely and builds a sequence model out of attention alone, the Transformer.
---

## Summary

The paper introduces the Transformer, an encoder–decoder architecture for sequence
transduction built only from attention and position-wise feed-forward layers. Removing
recurrence means every position can attend to every other position in a single step,
which makes training highly parallel.

The core operation is scaled dot-product attention, `softmax(QKᵀ / √d_k) V`. The scaling
keeps large dot products from pushing the softmax into regions with tiny gradients.
Several attention heads run in parallel (multi-head attention), each with its own
learned projections, and sinusoidal positional encodings give the model a sense of order.

On WMT 2014 English–German translation the model reached 28.4 BLEU, ahead of the
best previous results, at a fraction of their training cost.

## Analysis

- **What works:** the path length between any two tokens is constant, which makes
  long-range dependencies much easier to learn than in RNNs.
- **What it costs:** attention is quadratic in sequence length, a limitation that
  motivated a whole line of work on efficient attention.
- **Open question for me:** the positional encodings feel like the least principled
  part of the design. It is worth comparing them with learned and relative alternatives.

In hindsight, the most striking thing is how general the architecture turned out to be
far beyond machine translation.
