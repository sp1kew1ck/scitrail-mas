# nano-override · 关键实现与论文映射

运行范围：3adf61e154c3fe3fca428ad6bc3818b27a3b8291:nano-override

- batch = batch,time [batch@1] · https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py#L122-L128
- model = GPT [model@1] · https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py#L154-L160, https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py#L155-L161
- forward = causal_attention [forward@1] · https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L43-L49, https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L66-L72
- loss = cross_entropy [loss@1] · https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L185-L191
- method = active,active [method@1] · paper:1-2, https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L62-L68, https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L136-L142

## 核心解释

- The batch_size is set to 4 by the config file, overriding the script default of 12, while the CLI --batch_size=4 matches that value. [config@1, defaults@1]
- Evidence covers the batch_size default (12) and the config override (4), but no fact confirms the CLI --batch_size=4 override or the effective value at step 15. [defaults@1, config@1]

## 论文来源

Attention Is All You Need §3.2.3 (https://arxiv.org/abs/1706.03762); Language Models are Unsupervised Multitask Learners §2.3 (https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf)
