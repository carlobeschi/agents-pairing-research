import sys
from bisect import bisect_left


def main():
    input = sys.stdin.buffer.readline

    n = int(input())
    a = list(map(int, input().split()))

    # b[i] = smallest distance d such that A[i + d] >= 2 * A[i].
    # If no such index exists, b[i] = n - i.
    b = [bisect_left(a, 2 * x) - i for i, x in enumerate(a)]

    # Sparse table for range maximum queries.
    logs = [0] * (n + 1)
    for i in range(2, n + 1):
        logs[i] = logs[i >> 1] + 1

    sparse = [b]
    width = 2
    while width <= n:
        half = width >> 1
        prev = sparse[-1]
        size = n - width + 1
        sparse.append([
            max(prev[i], prev[i + half])
            for i in range(size)
        ])
        width <<= 1

    def range_max(left, right):
        length = right - left + 1
        k = logs[length]
        row = sparse[k]
        return max(row[left], row[right - (1 << k) + 1])

    q = int(input())
    ans = []

    for _ in range(q):
        l, r = map(int, input().split())
        l -= 1
        r -= 1

        length = r - l + 1
        low, high = 0, length // 2

        while low < high:
            k = (low + high + 1) // 2

            # The k lower mochi are at l ... l+k-1.
            # Their corresponding partners are length-k positions later.
            if range_max(l, l + k - 1) <= length - k:
                low = k
            else:
                high = k - 1

        ans.append(str(low))

    sys.stdout.write("\n".join(ans))


if __name__ == "__main__":
    main()