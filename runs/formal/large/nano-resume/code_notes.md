# nano-resume · 关键实现与论文映射

运行范围：3adf61e154c3fe3fca428ad6bc3818b27a3b8291:nano-resume

- batch = batch,time [batch@1] · https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py#L122-L128
- model = GPT [model@1] · https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py#L154-L160, https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py#L155-L161
- forward = causal_attention [forward@1] · https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L43-L49, https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L66-L72
- loss = cross_entropy [loss@1] · https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L185-L191
- method = active,active [method@1] · paper:1-2, https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L62-L68, https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L136-L142

## 核心解释

- The command-line override sets n_layer to 2, overriding the config file value of 4, while the script default is 12. [defaults@1, config@2]
- Evidence covers the CLI override n_layer=2, the script default of 12, and the config value of 4, but the checkpoint fixture's n_layer=4 is not represented by any fact ref. [defaults@1, config@2]

## 论文来源

Attention Is All You Need §3.2.3 (https://arxiv.org/abs/1706.03762); Language Models are Unsupervised Multitask Learners §2.3 (https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf)
