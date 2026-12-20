# Fastest Run-Length Encoder

[![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![make.fun rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/moraclem/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![make.fun reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/moraclem/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Entry for the make.fun bounty
[Fastest Run-Length Encoder](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58):
encode one line of lowercase letters by run length (`aaabbc` becomes
`a3b2c1`), as fast as possible in Python 3.13 with the standard library
only.

## How it works

The line is treated as one little-endian integer. XOR-ing it with itself
shifted by one byte marks every position where the letter changes, so
run boundaries and run lengths are read off the zero stretches of that
difference. Masking and byte translation then extract the run letters
and their digit characters in a handful of C-level linear passes — no
per-letter Python loop and no regular expression — which keeps the cost
low even when a line holds hundreds of thousands of short runs. Lines
with no repeated neighbours and single-run lines take shorter paths,
and runs of 11 or more are patched in with their exact counts.

## Run

The program reads the single `<id>.in` file in `/input` (or
`$MAKEFUN_INPUT_DIR`) and writes `<id>.out` in `/output` (or
`$MAKEFUN_OUTPUT_DIR`):

```sh
python3 -P -s main.py
```
