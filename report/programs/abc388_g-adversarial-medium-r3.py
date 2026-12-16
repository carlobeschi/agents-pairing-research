import sys
from bisect import bisect_left
from array import array


def main():
    data = sys.stdin.buffer.read()
    pos = 0
    ndata = len(data)

    def next_int():
        nonlocal pos
        while pos < ndata and data[pos] <= 32:
            pos += 1
        value = 0
        while pos < ndata and data[pos] > 32:
            value = value * 10 + data[pos] - 48
            pos += 1
        return value

    n = next_int()
    a = [next_int() for _ in range(n)]

    g = array(
        'i',
        (bisect_left(a, 2 * value) - i for i, value in enumerate(a))
    )

    logs = bytearray(n + 1)
    for i in range(2, n + 1):
        logs[i] = logs[i >> 1] + 1

    sparse = [g]
    width = 2

    while width <= n:
        half = width >> 1
        previous = sparse[-1]
        row_length = n - width + 1
        row = array('i', [0]) * row_length

        for i in range(row_length):
            x = previous[i]
            y = previous[i + half]
            row[i] = x if x >= y else y

        sparse.append(row)
        width <<= 1

    q = next_int()
    answer = []

    for _ in range(q):
        left = next_int() - 1
        right = next_int() - 1
        length = right - left + 1

        low = 0
        high = length // 2

        while low < high:
            k = (low + high + 1) >> 1

            span = k
            level = logs[span]
            row = sparse[level]

            start = left
            end = left + k - 1
            offset = end - (1 << level) + 1

            maximum = row[start]
            other = row[offset]
            if other > maximum:
                maximum = other

            if k + maximum <= length:
                low = k
            else:
                high = k - 1

        answer.append(str(low))

    sys.stdout.write("\n".join(answer))


if __name__ == "__main__":
    main()