import sys
from bisect import bisect_left

data = list(map(int, sys.stdin.buffer.read().split()))
p = 0

N = data[p]
p += 1

A = data[p:p + N]
p += N

# gap[i] = minimum index distance to a mochi at least twice as large
gap = [bisect_left(A, 2 * A[i]) - i for i in range(N)]

# Sparse table for range maximum queries
sparse = [gap]
block_size = 2

while block_size <= N:
    half = block_size >> 1
    prev = sparse[-1]
    sparse.append([
        max(prev[i], prev[i + half])
        for i in range(N - block_size + 1)
    ])
    block_size <<= 1


def range_max(left, right):
    """Maximum of gap[left:right], right exclusive."""
    length = right - left
    k = length.bit_length() - 1
    size = 1 << k
    row = sparse[k]
    return max(row[left], row[right - size])


Q = data[p]
p += 1
answer = []

for _ in range(Q):
    L = data[p] - 1
    R = data[p + 1] - 1
    p += 2

    M = R - L + 1

    low = 0
    high = M // 2 + 1

    while high - low > 1:
        k = (low + high) // 2

        if range_max(L, L + k) <= M - k:
            low = k
        else:
            high = k

    answer.append(str(low))

sys.stdout.write("\n".join(answer))