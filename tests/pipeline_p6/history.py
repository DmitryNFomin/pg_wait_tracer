"""In-tree pre-fix pure_life.c baselines, so no gate reads git history.

Each file is the src/core/pure_life.c blob of a P6 branch commit that a squash
merge does not publish. The sha256 below was taken from `git show
<commit>:src/core/pure_life.c` when the file was stored; a file whose bytes
differ is refused loudly before anything is built from it.
"""
import hashlib
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent / 'baselines'
SHA256 = {
    # Previous B (row-walk catalog, scattered access): --b-access and
    # --b-catalog-access compare it with the working tree. Git blob 36772011.
    '82510a65': '32b4678fe0ac9262242b30d08b402e539f5677797148e4991db379050d55e8e9',
    # Caches and descriptors kept between calls (blob of 8b46ebb8): the
    # concurrency pre-fix control. Git blob ed06a432.
    'c1bc9210': '35178749008b92ab214a688765febe6f42e0a63a11d89ce5955b6669fa0e3bfa',
}


class BaselineRefused(RuntimeError):
    pass


def pure_life(commit):
    """The verified bytes of the stored pure_life.c for commit."""
    if commit not in SHA256:
        raise BaselineRefused('BASELINE_REFUSED no stored pure_life.c for ' + commit)
    path = DIRECTORY / ('pure_life.' + commit + '.c')
    try:
        data = path.read_bytes()
    except OSError as error:
        raise BaselineRefused('BASELINE_REFUSED ' + str(path) + ' unreadable: ' + str(error)) from None
    actual = hashlib.sha256(data).hexdigest()
    if actual != SHA256[commit]:
        raise BaselineRefused('BASELINE_REFUSED ' + str(path) + ' sha256=' + actual +
                              ' recorded=' + SHA256[commit])
    return data
