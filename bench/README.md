# Benchmark inputs

The 12 formal cases cover three source families and four case types. Two separate cases are for development. See the case manifest for target commands and the gold manifest for the manually specified focus values. The scorer extends that manifest with family-level labels.

- nanoGPT, MIT, commit 3adf61e154c3fe3fca428ad6bc3818b27a3b8291. Snapshot includes the training entry, character data preparation, configurator, model and target config.
- PyTorch examples, BSD-3-Clause, commit acc295dc7b90714f1bf47f06004fc19a7fe235c4. Snapshot comprises the word_language_model subproject.
- PyTorch Geometric, MIT, commit 767ddba738b9203640c7b94279afaf7cfe210e1e. Snapshot includes the GCN example and relevant operators and transforms.

Each upstream license is included alongside its snapshot. Paper method cards are original summaries with links in the runner. Stale README snippets are explicit benchmark perturbations, separate from upstream files.

The probe rebuilds literal CLI declarations or config assignments from the pinned code. The resume case supplies an explicit small checkpoint metadata fixture. The nanoGPT Block probe reads the actual comprehension and evaluates its range using the effective layer count. PyG uses an extracted controlled source snapshot and a configuration probe. These observations establish configuration behavior. Full PyTorch or PyG forward passes and training are outside this experiment.

Three review cases are nano-resume (metadata overrides a CLI layer count), wlm-tied (recurrent weight sharing), and pyg-gdc (GDC changes where graph normalization occurs).
