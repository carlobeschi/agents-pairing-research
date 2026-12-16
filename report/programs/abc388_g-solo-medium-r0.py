import sys
from bisect import bisect_left


def main():
    input = sys.stdin.buffer.readline

    n = int(input())
    a = list(map(int, input().split()))

    dist = [bisect_left(a, 2 * x) - i for i, x in enumerate(a)]

    log = [0] * (n + 1)
    for i in range(2, n + 1):
        log[i] = log[i // 2] + 1

    sparse = [dist]
    length = 2

    while length <= n:
        prev = sparse[-1]
        half = length // 2
        cur_len = n - length + 1
        cur = [0] * cur_len

        for i in range(cur_len):
            x = prev[i]
            y = prev[i + half]
            cur[i] = x if x >= y else y

        sparse.append(cur)
        length <<= 1

    def range_max(left, right):
        length = right - left
        k = log[length]
        row = sparse[k]
        x = row[left]
        y = row[right - (1 << k)]
        return x if x >= y else y

    q = int(input())
    out = []

    for _ in range(q):
        l, r = map(int, input().split())
        l -= 1
        r -= 1

        m = r - l + 1
        low = 0
        high = m // 2 + 1

        while high - low > 1:
            k = (low + high) // 2

            if range_max(l, l + k) <= m - k:
                low = k
            else:
                high = k

        out.append(str(low))

    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    main()