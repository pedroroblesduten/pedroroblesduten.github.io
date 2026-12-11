---
# EXEMPLO: apague este arquivo ou substitua pelo seu post.
title: "Denoising Diffusion Probabilistic Models"
authors: [Jonathan Ho, Ajay Jain, Pieter Abbeel]
venue: NeurIPS 2020
link: https://arxiv.org/abs/2006.11239
tldr: Generating images by learning to reverse a gradual noising process, trained with a simple noise-prediction loss.
---

## Summary

A diffusion model defines a fixed forward process that slowly adds Gaussian noise to an
image over many steps (T = 1000 here), until nothing but noise is left. A neural network
then learns the reverse process, removing a little noise at each step.

The key practical contribution is the parameterization: instead of predicting the
denoised image directly, the network predicts the noise that was added. With this choice
the training objective reduces to a simple mean-squared error between true and predicted
noise, and it connects diffusion models to denoising score matching and Langevin dynamics.

The samples were competitive with the best GANs of the time, with an FID of 3.17 on
CIFAR-10.

## Analysis

- **Strength:** training is stable and easy. There is no adversarial game and no
  mode-collapse problem.
- **Weakness:** sampling needs one network evaluation per step, so generating an image
  is slow. Later work on faster samplers addresses exactly this.
- **Note to self:** the simplified loss drops the weighting of the variational bound and
  still gives better samples. Understanding why is worth a closer read.
