---
title: Formats
description: The formats that Pagurus can write its report in, and what reads them.
---

`--format` picks one of these:

| Format | For |
| --- | --- |
| `tty` | People. It's the default, and has colors unless you give `--no-color` |
| `json` | Scripts and other programs |
| `gnu` | Editors that read messages of compilers |
| `sarif` | Code scanning on GitHub, and other programs that read SARIF 2.1.0 |
| `gitlab_codeclimate` | Code quality reports in GitLab |
| `codeclimate` | Code Climate |
| `checkstyle` | Programs that read the XML of Checkstyle |
| `junit` | Programs that show the results of tests |
| `sonarqube` | SonarQube, as external issues |
| `codacy` | Codacy |

The reports name hadolint as the program, because other programs read that.

## An example of JSON

```console
$ pagurus --format json Dockerfile | jq '.[0]'
{
  "code": "DL3006",
  "column": 1,
  "file": "Dockerfile",
  "level": "warning",
  "line": 1,
  "message": "Always tag the version of an image explicitly"
}
```

## Several reports at once

Repeat `--format` and `--output`. The first output belongs to the first format, and so on. `-` is standard
output. An output without a format gets `tty`, and a format without an output goes to standard output.

```sh
pagurus -f sarif -o out.sarif -f tty -o - Dockerfile
```

The formats in `HADOLINT_FORMAT` come first, then the ones in a [config file](config-file.md), and then `--format`.
So with `format: json` in the config file, the command above writes JSON to `out.sarif`, SARIF to standard output,
and text there too.
