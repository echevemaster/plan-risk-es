"""Compare task names whatever their wording or ending."""

from os.path import commonprefix

from src.score import _normalise


def _strip_accents(text):
    return text.translate(str.maketrans("áéíóúü", "aeiouu"))


def _key(name):
    """Names made only of words the normaliser drops, such as "A", keep their own text."""
    return _normalise(name) or name.strip().lower()


def _reaches(links, start, goal):
    stack, seen = [start], set()
    while stack:
        node = stack.pop()
        if node == goal:
            return True
        if node not in seen:
            seen.add(node)
            stack += links[node]
    return False


def _same_word(word, heard):
    if len(word) < 4:
        return heard == word
    if len(heard) == 4 and len(word) > 4 and heard not in ("pero", "para", "como"):
        return heard[:3] == word[:3]  # mudo, mudanza
    shared = len(commonprefix([word, heard]))
    return shared >= 4 and 2 * shared >= max(len(word), len(heard))


def _hits(name, text):
    """How many words of the name are in the text, whatever their ending (mudanza, mudarme)."""
    words, heard = _key(name).split(), _normalise(text).split() + _strip_accents(text.lower()).split()
    return sum(any(_same_word(w, h) for h in heard) for w in words)
