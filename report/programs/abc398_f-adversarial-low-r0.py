import sys
from array import array

s = sys.stdin.readline().strip()
n = len(s)

t = s[::-1] + "#" + s
pi = array("I", [0]) * len(t)

for i in range(1, len(t)):
    j = pi[i - 1]

    while j and t[i] != t[j]:
        j = pi[j - 1]

    if t[i] == t[j]:
        j += 1

    pi[i] = j

palindromic_suffix_length = pi[-1]
prefix_length = n - palindromic_suffix_length

print(s + s[:prefix_length][::-1])