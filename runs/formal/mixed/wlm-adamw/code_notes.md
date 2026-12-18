# wlm-adamw · 关键实现与论文映射

运行范围：acc295dc7b90714f1bf47f06004fc19a7fe235c4:wlm-adamw

- batch = time,batch [batch@1] · https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L89-L95
- model = TransformerModel [model@1] · https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L103-L109
- forward = recurrent [forward@1] · https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/model.py#L48-L54
- loss = NLLLoss [loss@1] · https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L107-L113
- method = active,active [method@1] · paper:1-2, https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/model.py#L114-L120, https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/model.py#L140-L144, https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L103-L109

## 核心解释

- The script main.py is invoked with the --use-optimizer flag, which corresponds to the configured optimizer AdamW. [entry@1, loop@1]
- The use_optimizer flag is set to true in the configuration, enabling the AdamW optimizer defined in the training loop. [config@1, loop@1]

## 论文来源

Attention Is All You Need §3.2.3 and §3.4 (https://arxiv.org/abs/1706.03762)
