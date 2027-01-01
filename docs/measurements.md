# Measurements

[Speed](https://hemocyte.github.io/pagurus/speed/) compares Pagurus with hadolint. Here is what each version of
Pagurus gained over the one before, and what was tried without a gain. Older attempts, such as AVX2 and builds with
a recorded run, are in [decisions.md](decisions.md).

To compare two builds, run `scripts/benchmark --against FILE`. Also compare a build with a copy of itself, which
shows how large the noise is. Everything here was measured on an Intel Core i5-9500T with 6 cores and Ubuntu 26.04,
and the programs took turns. They had the same output for all 2,507 Dockerfiles of the corpus.

## After 0.2.1

Measured on 2027-01-01, with the 1,048 real Dockerfiles of the corpus and `--no-color -f json`. Only builds of Pagurus
took turns, and the noise was up to 1%. In `scripts/benchmark`, hadolint runs in between and empties the caches of the
processor, so there each time is a little longer. It gives 13% less time for the typical one instead of 15%.

| Dockerfiles | 0.2.1 | With the changes below |
| --- | ---: | ---: |
| Only `--version` | 0.42 ms | 0.42 ms |
| A small one | 0.49 ms | 0.49 ms |
| A typical one | 1.60 ms | 1.36 ms |
| The one with the most scripts, one thread | 10.4 ms | 7.2 ms |
| The one with the most scripts, 6 threads | 4.5 ms | 3.4 ms |
| 1,048 Dockerfiles, one thread | 856 ms | 658 ms |
| 1,048 Dockerfiles, 6 threads | 179 ms | 141 ms |
| Memory for a typical one | 3.5 MiB | 3.6 MiB |
| Memory for the one with the most scripts, 6 threads | 4.4 MiB | 4.3 MiB |
| Size of the program | 3.64 MiB | 3.64 MiB |

- **One `export` sets all the variables that a script can count on.** This gives nearly all of the gain.
- **All processors read the scripts of a large Dockerfile.** This took 12 to 14% off the time for the one with the
  most scripts, and 4 to 11% for others with many.

### Tried without a gain

- **Starting with the largest script.** In Limulus, starting with the largest file took a third off. Here it took 0.3%
  more or less for the 1,048 Dockerfiles, and up to 1.3% more for the one with the most scripts. The scripts of a
  Dockerfile are short, so no thread is left with a long one at the end.
- **Threads only from 6, 8 or 12 kB of scripts** instead of 4 kB. Dockerfiles in between took up to 40% longer, and
  the others the same.
- **Threads from a size of the Dockerfile** instead of its scripts, to read those. Files of 4 to 5 kB with few scripts
  took 31% longer.
