<img src="docs/logo.svg" width="128" alt="The logo of Pagurus, a hermit crab with a shipping container as its shell">

# Pagurus

Pagurus finds mistakes and bad practices in Dockerfiles, and in the shell scripts of their `RUN`
instructions. It's a port of [hadolint](https://github.com/hadolint/hadolint) 2.17.0 to
[Blood](https://blood-lang.org) that gives the same findings, in the same formats, with the same options. It
takes a fraction of the time and memory.

Pagurus is named after the hermit crab, which lives in a container and inspects it before moving in.

A `Dockerfile` such as this one

```dockerfile
FROM node
WORKDIR app
COPY . .
RUN npm install $PACKAGES
```

gives these findings:

```console
$ pagurus --no-color Dockerfile
Dockerfile:1 DL3006 warning: Always tag the version of an image explicitly
Dockerfile:2 DL3000 error: Use absolute WORKDIR
Dockerfile:4 DL3016 warning: Pin versions in npm. Instead of `npm install <package>` use `npm install <package>@<version>`
Dockerfile:4 SC2086 info: Double quote to prevent globbing and word splitting.
```

Pagurus is one program that needs nothing else. The `SC` findings come from
[Limulus](https://github.com/hemocyte/limulus), a port of [ShellCheck](https://www.shellcheck.net), which is
built in. If you use hadolint, your config files, `# hadolint` comments and `HADOLINT_` variables keep working.

The rules, their messages and most of the design are the work of the contributors to hadolint and ShellCheck.
Pagurus isn't an official project of either, so please
[report problems with it here](https://github.com/hemocyte/pagurus/issues) and not there. It's licensed
under the GPL, version 3, like both. Blood is pre-alpha, so each version of Pagurus needs one exact version of
Blood if you build it yourself.

## Install

There are programs for Linux on x86-64 and arm64, which run on any distribution, and for Macs with Apple
silicon and macOS 15 or newer. Set `platform` to `linux-x64`, `linux-arm64` or `macos-arm64`:

<!-- x-release-please-start-version -->

```sh
version=0.1.3
platform=linux-x64
curl -fLO "https://github.com/hemocyte/pagurus/releases/download/v$version/pagurus-$version-$platform.tar.gz"
curl -fLO "https://github.com/hemocyte/pagurus/releases/download/v$version/SHA256SUMS"
```

<!-- x-release-please-end -->

Check the download before you use it. The first command compares its SHA-256. The second needs the
[GitHub CLI](https://cli.github.com), and checks that a workflow of this repository built it:

```sh
sha256sum --check --ignore-missing SHA256SUMS   # on a Mac: shasum -a 256 --check --ignore-missing SHA256SUMS
gh attestation verify "pagurus-$version-$platform.tar.gz" --repo hemocyte/pagurus
```

Then unpack it, and put the program in a directory that's in your `PATH`:

```sh
tar -xzf "pagurus-$version-$platform.tar.gz"
mkdir -p ~/.local/bin
install -m 755 "pagurus-$version-$platform/pagurus" ~/.local/bin/
```

The program for macOS isn't notarized. If you download it with a browser, macOS blocks it until you run
`xattr -d com.apple.quarantine` on it.

To build it yourself, install Blood 0.0.28 and `clang`, and run `scripts/build` in a clone of this repository.
It writes `build/pagurus`.

## Use

```sh
pagurus Dockerfile                                     # one file, or several
pagurus - < Dockerfile                                 # standard input
pagurus --ignore DL3008 --error DL3006 Dockerfile      # without DL3008, and with DL3006 as an error
pagurus --failure-threshold error Dockerfile           # only errors make it fail
pagurus --format json Dockerfile                       # for other programs
pagurus -f sarif -o out.sarif -f tty -o - Dockerfile   # two formats at once
```

`pagurus --help` lists every option. The formats are `tty`, `json`, `checkstyle`, `codeclimate`,
`gitlab_codeclimate`, `gnu`, `codacy`, `sonarqube`, `sarif` and `junit`.

| Exit status | Meaning |
| ---: | --- |
| 0 | No finding is as severe as the threshold, which is `info` unless you set it. With the format `codeclimate` or `codacy` or the option `--no-fail`, it's 0 for any Dockerfile that can be read. |
| 1 | There are such findings, a file couldn't be read or parsed, or the command line isn't right |

hadolint's documentation explains [the `DL` rules](https://github.com/hadolint/hadolint/wiki), and ShellCheck's
[the `SC` ones](https://www.shellcheck.net/wiki/).

### In a Dockerfile

```dockerfile
# hadolint global ignore=DL3059
# hadolint shell=/bin/bash
FROM debian:12
# hadolint ignore=DL3008,SC2086
RUN apt-get install $PACKAGES
```

The first comment turns a rule off in the whole file, and the last one two rules for the next instruction. The
one in the middle names the shell that runs the scripts.

### Config file

Pagurus uses the file that `--config` names, or the first of these that exists:

- `.hadolint.yaml` or `.hadolint.yml` in the working directory
- `hadolint.yaml` or `hadolint.yml` in `$XDG_CONFIG_HOME`, or else in `~/.config`
- `hadolint.yaml`, `hadolint.yml`, `config.yaml` or `config.yml` in `~/.hadolint/`
- `~/.hadolint.yaml` or `~/.hadolint.yml`

```yaml
failure-threshold: warning    # error, warning, info, style, ignore or none
format: tty                   # or formats: [tty, json]
no-fail: false
no-color: false
verbose: false
ignored:
  - DL3008
override:
  error: [DL3006]
  warning: []
  info: [DL3059]
  style: []
trustedRegistries:
  - docker.io
  - "*.gcr.io"
label-schema:                 # text, email, url, semver, rfc3339, spdx or hash
  maintainer: email
  version: semver
strict-labels: false
disable-ignore-pragma: false
```

### Environment variables

`HADOLINT_NOFAIL`, `NO_COLOR`, `HADOLINT_VERBOSE`, `HADOLINT_FORMAT`, `HADOLINT_FAILURE_THRESHOLD`,
`HADOLINT_OVERRIDE_ERROR`, `HADOLINT_OVERRIDE_WARNING`, `HADOLINT_OVERRIDE_INFO`,
`HADOLINT_OVERRIDE_STYLE`, `HADOLINT_IGNORE`, `HADOLINT_TRUSTED_REGISTRIES`,
`HADOLINT_REQUIRE_LABELS`, `HADOLINT_STRICT_LABELS` and `HADOLINT_DISABLE_IGNORE_PRAGMA`. Lists have
commas between the items.

The command line wins over the config file, which wins over the environment. Lists from all three are added
together. That's also so for `--ignore`, although `--help` says otherwise, as in hadolint.

## Speed

Pagurus and hadolint 2.17.0 on the same Dockerfiles, with the same findings:

<!-- benchmark -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/speed-dark.svg">
  <img src="docs/speed-light.svg" width="720" alt="Time to check Dockerfiles. A typical Dockerfile, 47 lines and 7 RUN: hadolint 57.7 ms, Pagurus 2.21 ms. The Dockerfile with the most scripts, 164 lines and 66 RUN: hadolint with one processor 484 ms, Pagurus with one processor 12.2 ms, hadolint with 6 processors 525 ms, Pagurus with 6 processors 5.18 ms. 131 Dockerfiles, 8,867 lines and 516 RUN: hadolint with one processor 5.15 s, Pagurus with one processor 111 ms, hadolint with 6 processors 1.68 s, Pagurus with 6 processors 27.3 ms.">
</picture>

| Dockerfiles | | hadolint | Pagurus | Pagurus is |
| --- | --- | ---: | ---: | ---: |
| A small Dockerfile, 1 line and 0 `RUN` | Time | 3.37 ms | 0.76 ms | 4.4x faster |
| | Processor time | 4.58 ms | 0.68 ms | 6.8x less |
| | Memory | 13.0 MiB | 3.3 MiB | 4.0x less |
| A typical Dockerfile, 47 lines and 7 `RUN` | Time | 57.7 ms | 2.21 ms | 26x faster |
| | Processor time | 64.4 ms | 2.11 ms | 31x less |
| | Memory | 31.2 MiB | 3.5 MiB | 8.9x less |
| The Dockerfile with the most scripts, 164 lines and 66 `RUN` | Time, one processor | 484 ms | 12.2 ms | 40x faster |
| | Processor time, one processor | 484 ms | 12.1 ms | 40x less |
| | Memory, one processor | 35.7 MiB | 4.1 MiB | 8.6x less |
| | Time, 6 processors | 525 ms | 5.18 ms | 101x faster |
| | Processor time, 6 processors | 583 ms | 15.8 ms | 37x less |
| | Memory, 6 processors | 35.3 MiB | 4.3 MiB | 8.3x less |
| 131 Dockerfiles, 8,867 lines and 516 `RUN` | Time, one processor | 5.15 s | 111 ms | 46x faster |
| | Processor time, one processor | 5.15 s | 111 ms | 46x less |
| | Memory, one processor | 63.3 MiB | 8.7 MiB | 7.3x less |
| | Time, 6 processors | 1.68 s | 27.3 ms | 62x faster |
| | Processor time, 6 processors | 6.30 s | 128 ms | 49x less |
| | Memory, 6 processors | 63.8 MiB | 8.6 MiB | 7.4x less |
| Size of the program | | 49.1 MiB | 3.8 MiB | 13x smaller |

The small and the typical Dockerfile have too little to do for more than one processor. On one, Pagurus is 5.2 and 26 times as fast there.
Checking 66 of the 131 one by one, also on one processor, was 5.0 to 35 times as fast with Pagurus, with a median of 23.

Measured on 2026-12-26 on an Intel Core i5-9500T with 6 cores and Ubuntu 26.04.1 LTS. hadolint is the official program of release 2.17.0, and Pagurus 0.1.1 was built with Blood 0.0.23 in the same way as the released programs. Both ran with `--no-color -f json`.
<!-- /benchmark -->

Most of hadolint's time goes to the shell scripts, so a Dockerfile without any gains the least. hadolint spreads
whole Dockerfiles over the processors, and Pagurus also the scripts inside one. That's why a single Dockerfile with
many scripts gains so much more with 6 processors. The rows for one processor show the difference without that.

For a single Dockerfile, most of hadolint's memory is its own program file. How much of that file Linux keeps in
memory varies, and in other measurements hadolint used up to 18 MiB more.

The Dockerfiles are from public repositories, which [corpus/dockerfiles.tsv](corpus/dockerfiles.tsv) lists. The
typical one has the median size, and 95% of the others are larger than the small one. `scripts/benchmark`
measures the table again.

## Differences from hadolint

The output, the files and the exit status are the same, byte for byte. Error messages on standard error may have
other words, but they mean the same. Before each release, a comparison covers 1,351 Dockerfiles from public
repositories, 1,156 from hadolint's own tests, thousands of random changes of those, and 1,528 command lines,
config files and environments. It only allows these differences:

- `--help`, `--version` and the scripts for completion name Pagurus, which has a version number of its own. The
  reports still name hadolint, because other programs read that.
- hadolint crashes on a few Dockerfiles, such as one with `WORKDIR a`, and on config files that aren't UTF-8.
  Pagurus goes on.
- The output is UTF-8 in every locale. hadolint stops at a character that the locale doesn't have.
- The rules about commands skip a script that's nested very deeply, about 250 command substitutions inside each
  other, and Pagurus says so. From about 310 there are no `SC` findings either, only an SC1072 that says why.
- hadolint is a Haskell program and takes options such as `+RTS -s -RTS` for its runtime. Pagurus doesn't.
- Without the variable `HOME`, Pagurus doesn't look for a config file in the home directory.
- It refuses a config file with half of a surrogate pair, such as `"\ud83d"`, and goes on without it.

[docs/known-differences.toml](docs/known-differences.toml) has the cause and evidence for each. If you find
another one, please [report it](https://github.com/hemocyte/pagurus/issues/new?template=differs.yml).

## Contributing

[CONTRIBUTING.md](CONTRIBUTING.md) explains how to build, test and change Pagurus. Please report security
problems [in private](SECURITY.md).

## License and credits

Pagurus is licensed under the [GNU GPL, version 3](LICENSE). It's a derivative work of these, which have the
same license:

- [hadolint](https://github.com/hadolint/hadolint) by Lukas Martinelli and contributors. The rules, their
  messages, the formats and the tests come from it.
- [language-docker](https://github.com/hadolint/language-docker) by Lukas Martinelli, Pedro Tacla Yamada, José
  Lorenzo Rodríguez and contributors. The parser for Dockerfiles follows its grammar.
- [ShellCheck](https://github.com/koalaman/shellcheck) by Vidar Holen and contributors. The shell checks come from
  it, through [Limulus](https://github.com/hemocyte/limulus).

The released programs contain parts of Blood, and data from Unicode, under the licenses below. Blood prints numbers
in a way that follows [Żmij](https://github.com/vitaut/zmij) by Victor Zverovich, which has the same license, and
[Dragonbox](https://github.com/jk-jeon/dragonbox) by Junekey Jeon, under the Apache License 2.0 with LLVM
exceptions. The programs for Linux also contain the [GNU C library](https://www.gnu.org/software/libc/), under
the LGPL, version 2.1 or newer.

<details>
<summary>License of Blood and Żmij</summary>

```text
MIT License

Copyright (c) 2026 Anomaly
Copyright (c) 2025 Victor Zverovich

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>

<details>
<summary>License of the Unicode data</summary>

```text
UNICODE LICENSE V3

COPYRIGHT AND PERMISSION NOTICE

Copyright © 1991-2026 Unicode, Inc.

NOTICE TO USER: Carefully read the following legal agreement. BY
DOWNLOADING, INSTALLING, COPYING OR OTHERWISE USING DATA FILES, AND/OR
SOFTWARE, YOU UNEQUIVOCALLY ACCEPT, AND AGREE TO BE BOUND BY, ALL OF THE
TERMS AND CONDITIONS OF THIS AGREEMENT. IF YOU DO NOT AGREE, DO NOT
DOWNLOAD, INSTALL, COPY, DISTRIBUTE OR USE THE DATA FILES OR SOFTWARE.

Permission is hereby granted, free of charge, to any person obtaining a
copy of data files and any associated documentation (the "Data Files") or
software and any associated documentation (the "Software") to deal in the
Data Files or Software without restriction, including without limitation
the rights to use, copy, modify, merge, publish, distribute, and/or sell
copies of the Data Files or Software, and to permit persons to whom the
Data Files or Software are furnished to do so, provided that either (a)
this copyright and permission notice appear with all copies of the Data
Files or Software, or (b) this copyright and permission notice appear in
associated Documentation.

THE DATA FILES AND SOFTWARE ARE PROVIDED "AS IS", WITHOUT WARRANTY OF ANY
KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT OF
THIRD PARTY RIGHTS.

IN NO EVENT SHALL THE COPYRIGHT HOLDER OR HOLDERS INCLUDED IN THIS NOTICE
BE LIABLE FOR ANY CLAIM, OR ANY SPECIAL INDIRECT OR CONSEQUENTIAL DAMAGES,
OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS,
WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION,
ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THE DATA
FILES OR SOFTWARE.

Except as contained in this notice, the name of a copyright holder shall
not be used in advertising or otherwise to promote the sale, use or other
dealings in these Data Files or Software without prior written
authorization of the copyright holder.
```

</details>
