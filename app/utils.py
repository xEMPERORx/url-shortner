import string
from snowflake import SnowflakeGenerator

BASE62 = string.digits + string.ascii_lowercase + string.ascii_uppercase

generator = SnowflakeGenerator(instance=1)


def get_next_id() -> int:
    return next(generator)

def encode_base62(num:int) ->str:
    """Converts an integer ID to a Base62 string."""
    if num == 0:
        return BASE62[0]

    arr = []
    base = len(BASE62)
    while num:
        num, rem = divmod(num, base)
        arr.append(BASE62[rem])


    return ''.join(reversed(arr))

def decode_base62(string_val):
    """Converts a Base62 string back to its original integer ID."""
    base = len(BASE62)
    num = 0
    for char in string_val:
        num = num * base + BASE62.index(char)
    return num
