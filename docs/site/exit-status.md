---
title: Exit status
description: When Pagurus fails, for scripts and CI.
---

| Exit status | Meaning |
| ---: | --- |
| 0 | No finding is as severe as the threshold |
| 1 | There are such findings, a file couldn't be read or parsed, a report couldn't be written, or the command line isn't right or names no Dockerfile |

## The threshold

The threshold is `info` unless you set it with `--failure-threshold`, a [config file](config-file.md) or
`HADOLINT_FAILURE_THRESHOLD`. This only fails for errors, and still prints the other findings:

```sh
pagurus --failure-threshold error Dockerfile
```

`none` and `ignore` don't turn that off. They are the lowest levels, so any finding fails, also one of the level
`style`.

## Never fail because of findings

With the format `codeclimate` or `codacy` or the option `--no-fail`, the status is 0 for any Dockerfile that can
be read.

## `pagurus update`

`pagurus update` ends with 0 if it updated Pagurus or had nothing to do, and with 2 if it failed.
`pagurus update --check` ends with 0 if you have the newest version, 1 if there's a newer one, and 2 if it
couldn't find out.
