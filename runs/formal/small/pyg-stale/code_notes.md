# pyg-stale · 关键实现与论文映射

运行范围：767ddba738b9203640c7b94279afaf7cfe210e1e:pyg-stale

- model = GCN [model@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L47-L53
- forward = message_passing [forward@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L57-L63
- loss = cross_entropy [loss@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L79-L85

## 核心解释

- The script examples/gcn.py uses the GDC preprocessing method with the use_gdc flag set to false by default. [entry@1, defaults@1, preprocess@1]
- The evidence confirms that the default value for use_gdc is false, as indicated by the defaults@1 fact. [defaults@1]

## 论文来源

Semi-Supervised Classification with Graph Convolutional Networks §2 (https://arxiv.org/abs/1609.02907)
