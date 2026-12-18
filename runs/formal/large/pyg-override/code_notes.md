# pyg-override · 关键实现与论文映射

运行范围：767ddba738b9203640c7b94279afaf7cfe210e1e:pyg-override

- model = GCN [model@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L47-L53
- forward = message_passing [forward@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L57-L63
- loss = cross_entropy [loss@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L79-L85
- method = active,active [method@1] · paper:1-2, https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L51-L57, https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/torch_geometric/nn/conv/gcn_conv.py#L261-L267

## 核心解释

- The script examples/gcn.py defaults to the Cora dataset, but the config sets the dataset to CiteSeer, which is loaded as a Planetoid dataset with NormalizeFeatures preprocessing. [entry@1, defaults@1, config@1, data@1, preprocess@1]
- Evidence covers the entry script, default and configured dataset values, and the Planetoid data class, but does not include a measurement confirming the CiteSeer dataset is actually loaded at runtime. [entry@1, defaults@1, config@1, data@1]

## 论文来源

Semi-Supervised Classification with Graph Convolutional Networks §2 (https://arxiv.org/abs/1609.02907)
