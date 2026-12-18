# pyg-gdc · 关键实现与论文映射

运行范围：767ddba738b9203640c7b94279afaf7cfe210e1e:pyg-gdc

- batch = nodes,features [batch@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L78-L84
- model = GCN [model@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L47-L53
- forward = message_passing [forward@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L57-L63
- loss = cross_entropy [loss@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L79-L85
- method = active,partial [method@1] · paper:1-2, https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L51-L57, https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L35-L41, https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/torch_geometric/transforms/gdc.py#L23-L29

## 核心解释

- The --use_gdc flag enables GDC preprocessing, overriding the script default of false. [defaults@1, config@1, preprocess@1]
- Evidence covers the use_gdc flag via defaults@1 (false), config@1 (true), and preprocess@1 (GDC), with method@1 and launch@1 describing the probe. [defaults@1, config@1, preprocess@1, method@1, launch@1]

## 论文来源

Semi-Supervised Classification with Graph Convolutional Networks §2 (https://arxiv.org/abs/1609.02907)
