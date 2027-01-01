---
title: Options
description: Every option of the command line.
---

```text
pagurus [options] [Dockerfile...]
```

`pagurus --help` prints a shorter version of this page. You can give the options that are marked with "Repeat"
more than once.

`pagurus update` gets the newest version, and `pagurus update --check` only says whether there is one.
[Install](install.mdx#update-it) has more about it.

## Files

| Option | What it does |
| --- | --- |
| `-c`, `--config FILE` | Uses this [config file](config-file.md) |
| `-o`, `--output FILE` | Writes the report to a file, or to standard output with `-`. Repeat it to go with each `--format` |
| `--file-path-in-report PATH` | Names this path in the report instead of the real one. It works for `checkstyle`, `codeclimate`, `gitlab_codeclimate`, `junit` and `sonarqube`, and helps when Pagurus runs in a container. If a file can't be parsed, the two for Code Climate still name the real path |

## Findings

| Option | What it does |
| --- | --- |
| `--ignore RULE` | Turns a rule off. Repeat |
| `--error RULE`, `--warning RULE`, `--info RULE`, `--style RULE` | Gives a rule this level. Repeat |
| `--disable-ignore-pragma` | Skips the [comments](in-a-dockerfile.md) that turn rules off |
| `--trusted-registry REGISTRY` | Allows images from this registry, such as `docker.io` or `*.gcr.io`, and reports the others. Repeat |
| `--require-label LABEL:FORMAT` | Requires a label of this format, such as `version:semver`. The formats are `text`, `email`, `url`, `semver`, `rfc3339`, `spdx` and `hash`. Repeat |
| `--strict-labels` | Reports labels that aren't in `--require-label` or `label-schema` |

## Output

| Option | What it does |
| --- | --- |
| `-f`, `--format FORMAT` | Picks the [format](formats.md) of the report, which is `tty` by default. Repeat |
| `--no-color` | Prints without colors |
| `-V`, `--verbose` | Also prints what Pagurus does to standard error |

## Exit status

| Option | What it does |
| --- | --- |
| `-t`, `--failure-threshold LEVEL` | Fails only for findings of this level or higher. It's `error`, `warning`, `info`, `style`, `ignore` or `none`, and `info` by default. With the last three, any finding fails |
| `--no-fail` | Doesn't fail because of findings |

[Exit status](exit-status.md) has more.

## Help

| Option | What it does |
| --- | --- |
| `-h`, `--help` | Prints all options, except for the ones below |
| `-v`, `--version` | Prints the version |

## Completion

Your shell can complete options, formats and file names when you press Tab. It needs a script for that:

| Option | What it does |
| --- | --- |
| `--bash-completion-script PROGRAM` | Prints the script for Bash |
| `--zsh-completion-script PROGRAM` | Prints the script for Zsh |
| `--fish-completion-script PROGRAM` | Prints the script for fish |

`PROGRAM` is how you start Pagurus, so usually `pagurus`. For Bash, add this line to `~/.bashrc`:

```sh
eval "$(pagurus --bash-completion-script pagurus)"
```

For fish, write the script to this file:

```sh
pagurus --fish-completion-script pagurus > ~/.config/fish/completions/pagurus.fish
```

For Zsh, write it to a file named `_pagurus` in one of the folders of your `fpath`.
