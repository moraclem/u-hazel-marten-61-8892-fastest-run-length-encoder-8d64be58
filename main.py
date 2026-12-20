import os

# Byte-translation tables, built once at startup.
# MASKT: a zero byte stays zero, every other byte becomes 0xff.
# ZT:    a zero byte becomes 1, every other byte becomes 0.
MASKT = b"\x00" + b"\xff" * 255
ZT = b"\x01" + b"\x00" * 255


def counts_of_long_runs(diff):
    """Lengths of runs of 11 or more, in order.

    In `diff` a run of length L shows up as L-1 zero bytes in a row, so a
    run of 11 or more is a stretch of at least 10 zeros.  The search for
    each stretch is a C-level bytes.find; only the tail of a stretch is
    walked, first byte by byte for a short stretch and then in chunks for
    a very long one.
    """
    counts = []
    n = len(diff)
    pos = diff.find(b"\x00" * 10)
    while pos != -1:
        end = pos + 10
        limit = end + 32
        if limit > n:
            limit = n
        while end < limit and diff[end] == 0:
            end += 1
        while end < n and diff[end] == 0:
            chunk = diff[end:end + 4096]
            stripped = chunk.lstrip(b"\x00")
            end += len(chunk) - len(stripped)
            if stripped:
                break
        counts.append(end - pos + 1)
        pos = diff.find(b"\x00" * 10, end)
    return counts


def encode(data):
    """Run-length encode one line of lowercase letters, as bytes.

    The whole line is treated as one little-endian integer.  XOR-ing it
    with itself shifted by one byte gives a `diff` whose byte i is zero
    exactly when letters i and i+1 are the same, so run boundaries and
    run lengths are both read off the zero stretches of `diff`.  Every
    step after that is a C-level pass over the bytes (translation,
    masking, slice assignment); there is no per-letter Python loop and
    no regular expression, so the cost stays a small number of linear
    passes even when there are hundreds of thousands of runs.
    """
    n = len(data)
    if n == 0:
        return b""
    value = int.from_bytes(data, "little")
    diff = (value ^ (value >> 8)).to_bytes(n, "little")

    if b"\x00" not in diff:
        # No two neighbours are equal: every run has length 1, so the
        # answer is the line with a '1' interleaved after each letter.
        buf = bytearray(2 * n)
        buf[0::2] = data
        buf[1::2] = b"1" * n
        return bytes(buf)

    if (n > 64 and diff[:32] == b"\x00" * 32
            and diff[-33:-1] == b"\x00" * 32
            and len(diff.lstrip(b"\x00")) == 1):
        # One run fills the whole line.
        return bytes([data[0]]) + str(n).encode()

    # mask has 0xff at each run start and 0 elsewhere: position 0 always
    # starts a run, and position i > 0 starts one when diff[i-1] != 0.
    mask = b"\xff" + diff[:-1].translate(MASKT)
    mask_int = int.from_bytes(mask, "little")
    # Keeping only the run-start bytes of the line and deleting the zero
    # bytes left behind gives the run letters in order.
    letters = (value & mask_int).to_bytes(n, "little").translate(None, b"\x00")

    # z has a 1 byte wherever diff is zero.  AND-ing z with its own
    # byte shifts builds, for each k, the indicator of "at least k zero
    # bytes in a row starting here"; summing those indicators for
    # k = 1..9 gives, at each run start, min(run length - 1, 9).  One
    # extra term separates a run of exactly 10 from longer runs.  All
    # byte values stay below 256, so the integer addition never carries
    # between neighbouring bytes.
    z = int.from_bytes(diff.translate(ZT), "little")
    term = z
    stretch = z
    total = z
    for _ in range(8):
        term >>= 8
        stretch &= term
        total += stretch
    total += stretch & (term >> 8)

    # Adding 49 ('1') to every byte turns the capped stretch length at a
    # run start into its digit character: 0..8 become '1'..'9', the
    # exactly-10 marker 9 becomes ':' and 10 (a run of 11 or more)
    # becomes ';'.  Masking to run starts and deleting zero bytes then
    # leaves one digit character per run, in order.
    digits = ((total + int.from_bytes(b"1" * n, "little"))
              & mask_int).to_bytes(n, "little").translate(None, b"\x00")

    buf = bytearray(2 * len(letters))
    buf[0::2] = letters
    buf[1::2] = digits
    out = bytes(buf)
    if b":" in digits:
        out = out.replace(b":", b"10")
    if b";" in digits:
        counts = counts_of_long_runs(diff)
        parts = out.split(b";")
        pieces = [parts[0]]
        for i, count in enumerate(counts):
            pieces.append(str(count).encode())
            pieces.append(parts[i + 1])
        out = b"".join(pieces)
    return out


input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
name = ""
for entry in os.listdir(input_dir):
    if entry.endswith(".in"):
        name = entry
        break
with open(os.path.join(input_dir, name), "rb") as handle:
    raw = handle.read()
end = len(raw)
while end > 0 and raw[end - 1] in (10, 13):
    end -= 1
result = encode(memoryview(raw)[:end])
fd = os.open(os.path.join(output_dir, name[:-3] + ".out"),
             os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
try:
    os.fchmod(fd, 0o644)
    os.write(fd, result)
finally:
    os.close(fd)
