"""Semi-supervised learning experiments.

Candidate algorithms: Label Propagation, Label Spreading and Self-training.
Each module exposes a thin, documented wrapper around scikit-learn so that
experiments stay comparable. Algorithm choice must be justified after
inspecting the dataset and label distribution — nothing here assumes a
particular method is appropriate.
"""
