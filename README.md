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

**[The documentation](https://hemocyte.github.io/pagurus/)** has every option and setting, how
[fast](https://hemocyte.github.io/pagurus/speed/) Pagurus is, and the few
[differences from hadolint](https://hemocyte.github.io/pagurus/differences/).

The rules, their messages and most of the design are the work of the contributors to hadolint and ShellCheck.
Pagurus isn't an official project of either, so please
[report problems with it here](https://github.com/hemocyte/pagurus/issues) and not there. It's licensed
under the GPL, version 3, like both.

## Install

There are programs for Linux on x86-64 and arm64, which run on any distribution, and for Macs with Apple
silicon and macOS 15 or newer. Set `platform` to `linux-x64`, `linux-arm64` or `macos-arm64`:

```sh
version=0.2.0
platform=linux-x64
curl -fLO "https://github.com/hemocyte/pagurus/releases/download/v$version/pagurus-$version-$platform.tar.gz"
curl -fLO "https://github.com/hemocyte/pagurus/releases/download/v$version/SHA256SUMS"
sha256sum --check --ignore-missing SHA256SUMS   # on a Mac: shasum -a 256 --check --ignore-missing SHA256SUMS

tar -xzf "pagurus-$version-$platform.tar.gz"
mkdir -p ~/.local/bin
install -m 755 "pagurus-$version-$platform/pagurus" ~/.local/bin/
```

[Install](https://hemocyte.github.io/pagurus/install/) also explains how to check where a program was built, how to
update, remove or build it, and [Use](https://hemocyte.github.io/pagurus/use/#in-ci) how to run it in CI.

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
