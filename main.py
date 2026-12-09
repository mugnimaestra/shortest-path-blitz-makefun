import posix
import sys

sys.path.insert(0, __file__.rpartition("/")[0])
from _sp import solve

solve()
posix._exit(0)
