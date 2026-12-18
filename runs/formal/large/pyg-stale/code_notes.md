# pyg-stale · 关键实现与论文映射

运行范围：767ddba738b9203640c7b94279afaf7cfe210e1e:pyg-stale

- model = GCN [model@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L47-L53
- forward = message_passing [forward@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L57-L63
- loss = cross_entropy [loss@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L79-L85
- method = active,active [method@1] · paper:1-2, https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L51-L57, https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L35-L41, https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/torch_geometric/nn/conv/gcn_conv.py#L261-L267

## 核心解释

- With use_gdc false, the script default, the GCN example runs on Planetoid data without GDC preprocessing, using message passing, cross-entropy loss, and an Adam loop, writing to stdout. [defaults@1, config@1, data@1, preprocess@1, model@1, forward@1, loss@1, loop@1, output@1]
- Evidence covers the entry script, default/config use_gdc values, GDC preprocessing, and method statuses, but no fact directly measures the runtime use_gdc behavior for this invocation. [entry@1, defaults@1, config@1, preprocess@1, method@1]

## 论文来源

Semi-Supervised Classification with Graph Convolutional Networks §2 (https://arxiv.org/abs/1609.02907)
