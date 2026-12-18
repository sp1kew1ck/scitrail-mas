# pyg-override · 运行指南

运行范围：767ddba738b9203640c7b94279afaf7cfe210e1e:pyg-override

## 目标命令

    python examples/gcn.py --dataset CiteSeer

探针验证级别：config_probe。配置探针基于固定源码的 AST 和本地夹具。

- entry = examples/gcn.py [entry@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L12-L18
- config = CiteSeer [config@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L8-L14
- loop = Adam [loop@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L69-L75
- output = stdout [output@1] · https://github.com/pyg-team/pytorch_geometric/blob/767ddba738b9203640c7b94279afaf7cfe210e1e/examples/gcn.py#L109-L111
- launch = config_probe [launch@1] · probe:1-1
