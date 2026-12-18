# pyg-override · 关键实现与论文映射

运行范围：767ddba738b9203640c7b94279afaf7cfe210e1e:pyg-override

- model = GCN [model@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L47-L53
- loss = cross_entropy [loss@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L79-L85
- method = active,active [method@1] · paper:1-2, https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L51-L57, https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/torch_geometric/nn/conv/gcn_conv.py#L261-L267

## 核心解释

- The dataset is set to CiteSeer via the command-line argument, overriding the default Cora. [config@1, defaults@1]
- The configured dataset CiteSeer overrides the script default Cora within the Planetoid data family. [config@1, defaults@1, data@1]

## 论文来源

Semi-Supervised Classification with Graph Convolutional Networks §2 (https://arxiv.org/abs/1609.02907)
