from .round_robin import run as round_robin
from .swiss import run as swiss
from .elimination import run as elimination
from .base import (
    play_match,
    make_strengths,
    make_match_fn,
    MatchFn,
    SUPERIORITY_FUNCTIONS,
    SUPERIORITY_LABELS,
)
