# wlm-override · 关键实现与论文映射

运行范围：acc295dc7b90714f1bf47f06004fc19a7fe235c4:wlm-override

- batch = batch,time [batch@1] · https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L134-L140, https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L89-L95
- model = TransformerModel [model@1] · https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L105-L111
- forward = causal_attention [forward@1] · https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/model.py#L140-L144, https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/model.py#L120-L126
- loss = NLLLoss [loss@1] · https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L107-L113
- method = active,inactive [method@1] · paper:1-2, https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/model.py#L116-L122, https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/model.py#L140-L144, https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L103-L109

## 核心解释

- The Transformer model is selected via the --model Transformer argument, overriding the script default of LSTM, and the trained model is saved to model-transformer.pt. [defaults@1, config@1, output@1]
- Evidence covers the Transformer model selection, its TransformerModel implementation, causal attention, NLLLoss, AdamW, and the output path model-transformer.pt, but no fact addresses the --save flag semantics or the step-15 state. [model@1, forward@1, loss@1, loop@1, output@1, config@1]

## 论文来源

Attention Is All You Need §3.2.3 and §3.4 (https://arxiv.org/abs/1706.03762)
