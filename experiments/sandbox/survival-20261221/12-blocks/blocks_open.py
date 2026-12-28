"""Use the same variable in multiple slots. No special cases for degree or shape."""
import itertools
from functools import lru_cache
from blocks import product,extract,Builder

@lru_cache(None)
def fill(shape,d):
    # Open substitution can merge two previously distinct argument roles.
    return tuple(sorted({product(tuple(sorted(i for i,k in zip(args,shape) for _ in range(k))))
              for args in itertools.product(range(d),repeat=len(shape))}))

def open_library(library,d):
    return tuple(sorted({expr for shape in library for expr in fill(shape,d)}))

def make_next(teacher):
    """Start a new task after a known boundary. Only the template library crosses."""
    return Builder(teacher.d,open_library(extract(teacher.g),teacher.d),
                   every=teacher.every,depth=teacher.depth)
