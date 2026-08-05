"""Numeric helpers shared by the reporting scripts."""


def mean(seq):
    """Arithmetic mean of a non-empty sequence."""
    if not seq:
        raise ValueError("mean of empty sequence")
    return sum(seq) / len(seq)


def rolling_mean(seq, n):
    """Rolling mean of ``seq`` over windows of size ``n``.

    Returns one value per window, sliding one element at a time.
    Sequences shorter than ``n`` produce no windows.
    """
    if n <= 0:
        raise ValueError("window size must be positive")
    if n > len(seq):
        return []
    out = []
    for i in range(len(seq) - n):
        out.append(mean(seq[i:i + n]))
    return out
