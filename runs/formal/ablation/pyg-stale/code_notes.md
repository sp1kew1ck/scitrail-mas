# pyg-stale · 关键实现与论文映射

运行范围：767ddba738b9203640c7b94279afaf7cfe210e1e:pyg-stale

- model = GCN [model@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L47-L53
- forward = message_passing [forward@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L57-L63, https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/torch_geometric/nn/conv/gcn_conv.py#L28-L34
- loss = cross_entropy [loss@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L79-L85

## 核心解释

- The script examples/gcn.py uses the GDC preprocessing method with the use_gdc flag set to false by default. [entry@1, defaults@1, preprocess@1]
- The evidence confirms that the GDC preprocessing is applied to the Planetoid dataset before the GCN model's message_passing forward pass. [preprocess@1, data@1, model@1, forward@1]

## 论文来源

Semi-Supervised Classification with Graph Convolutional Networks §2 (https://arxiv.org/abs/1609.02907)
