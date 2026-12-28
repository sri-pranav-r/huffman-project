# Huffman File Compressor

[![Tests](https://github.com/sri-pranav-r/huffman-project/actions/workflows/tests.yml/badge.svg)](https://github.com/sri-pranav-r/huffman-project/actions/workflows/tests.yml)

A lossless file compressor written from scratch in C. It builds a Huffman tree with a binary min heap, packs the codes into bits, and can print the code table and the tree so you can see what it did. A small web page lets you drop in a file and get the compressed or restored one back.

![Web page showing the size saved for a compressed file](docs/images/web-page.png)

## Quick start
You need a C compiler and `make`. The web page also needs Python 3, with no extra packages.

### Command line
```
cd backend
make
./huff compress   ../samples/sample.txt sample.huf
./huff decompress sample.huf restored.txt
cmp ../samples/sample.txt restored.txt      # no output means identical
```

Compressing prints the sizes, the number of distinct symbols, the code table and the tree.

### Web page
```
python3 frontend/server.py
```

Open http://localhost:8000. The server builds the C program the first time if it needs to, and only accepts connections from your own computer.

## Project structure
```
backend/            the compressor
  huffman.h         structs and function declarations
  heap.c            min heap: insert, extract the minimum
  huffman.c         frequency count, tree, codes, compress, decompress
  main.c            command line
  Makefile
frontend/           web page
  server.py         standard-library web server that runs the C program
  index.html
samples/            files to try
tests/              round trips and damaged files
```

## How it works

1. **Count frequencies.** Read the file byte by byte and do `freq[c]++` on an
   `int freq[256]` array. The byte value is used directly as the array index,
   so no hash function is needed.
2. **Build the tree with a min heap.** Every symbol with a non-zero count
   becomes a leaf node and is inserted into a min heap ordered by frequency.
   While the heap has more than one node: extract the two smallest, create a
   parent whose frequency is their sum, insert the parent. The last node is
   the root of the Huffman tree.
3. **Generate codes by traversal.** Depth-first traversal from the root.
   Going left appends `0`, going right appends `1`. When a leaf is reached the
   path so far is that symbol's code. Frequent symbols end up near the root
   and get short codes.
4. **Write the compressed file.** A small header (the letters `HUF`, which
   symbols exist and their counts, plus the original byte count), then every byte of the input
   replaced by its code. Bits are packed 8 to a byte using shift and OR.
5. **Decompress.** Check the `HUF` marker (so a random file gives a clean
   error instead of garbage), read the header, rebuild the same tree with the same
   function, then walk the tree one bit at a time: `0` go left, `1` go right,
   on a leaf output the symbol and jump back to the root.
6. **Free memory.** The tree is freed with a post-order traversal so children
   are freed before their parent.

## Limits
- Files must be smaller than 2 GB, because counts are stored in an `int`.
- The header uses the computer's own byte order, so restore a `.huf` file on the same kind of machine that made it.
- Files that are already compressed, very small, or random can come out larger, because the header is stored too.

## Tests
```
make -C backend
python3 -m unittest discover -s tests -v
```

The tests compress and restore the samples, every byte value, random data and long codes, and check that damaged files give a clear error. GitHub Actions runs them with memory checks (AddressSanitizer) turned on.

## License
MIT. See [LICENSE](LICENSE).
