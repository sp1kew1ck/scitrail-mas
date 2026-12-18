# pyg-gdc · 关键实现与论文映射

运行范围：767ddba738b9203640c7b94279afaf7cfe210e1e:pyg-gdc

- batch = nodes,features [batch@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L78-L84
- model = GCN [model@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L47-L53
- forward = message_passing [forward@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L57-L63, https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/torch_geometric/nn/conv/gcn_conv.py#L28-L34
- loss = cross_entropy [loss@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L79-L85

## 核心解释

- The script examples/gcn.py is launched with the --use_gdc flag, which overrides the default false value to true, configuring the GDC preprocessing for the Planetoid dataset. [entry@1, defaults@1, config@1, data@1, preprocess@1, launch@1]
- The use_gdc flag is set to true in the config, overriding the script default of false, and corresponds to the GDC preprocessing step applied to the Planetoid dataset. [config@1, defaults@1, preprocess@1, data@1]

## 论文来源

Semi-Supervised Classification with Graph Convolutional Networks §2 (https://arxiv.org/abs/1609.02907)
