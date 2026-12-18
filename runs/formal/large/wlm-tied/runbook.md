# wlm-tied · 运行指南

运行范围：acc295dc7b90714f1bf47f06004fc19a7fe235c4:wlm-tied

## 目标命令

    python main.py --tied --emsize 64 --nhid 64 --dry-run

探针验证级别：config_probe。配置探针基于固定源码的 AST 和本地夹具。

- entry = main.py [entry@1] · https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L11-L17
- config = True [config@1] · https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L34-L40
- loop = AdamW [loop@1] · https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L109-L115, https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L189-L195
- output = model.pt [output@1] · https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L40-L46
- launch = config_probe [launch@1] · probe:1-1
