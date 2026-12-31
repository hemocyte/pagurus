---
title: Exit status
description: When Pagurus fails, for scripts and CI.
---

| Exit status | Meaning |
| ---: | --- |
| 0 | No finding is as severe as the threshold |
| 1 | There are such findings, a file couldn't be read or parsed, or the command line isn't right |

## The threshold

The threshold is `info` unless you set it with `--failure-threshold`, a [config file](config-file.md) or
`HADOLINT_FAILURE_THRESHOLD`. This only fails for errors, and still prints the other findings:

```sh
pagurus --failure-threshold error Dockerfile
```

## Never fail because of findings

With the format `codeclimate` or `codacy` or the option `--no-fail`, the status is 0 for any Dockerfile that can
be read.
