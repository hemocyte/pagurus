---
title: Config file
description: Where Pagurus looks for a config file, and every setting that it can have.
---

A config file has the settings for a project, or for all of yours.

## Where it looks

Pagurus uses the file that `--config` names, or the first of these that exists:

1. `.hadolint.yaml` or `.hadolint.yml` in the working directory
2. `hadolint.yaml` or `hadolint.yml` in `$XDG_CONFIG_HOME`, or else in `~/.config`
3. `hadolint.yaml`, `hadolint.yml`, `config.yaml` or `config.yml` in `~/.hadolint/`
4. `~/.hadolint.yaml` or `~/.hadolint.yml`

## Every setting

All of them are optional.

```yaml title=".hadolint.yaml"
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

Pagurus skips a setting that it doesn't know. If something else is wrong in the file, it says so on standard error and
goes on without the whole file.

[Options](options.md) explains what each one does, because the command line has the same ones.

## What wins

The command line wins over the config file, which wins over
[environment variables](environment-variables.md).

Lists from all three are added together. That's also so for `--ignore`, although `--help` says otherwise, as in
hadolint. Two kinds of lists can disagree with each other:

- **The level of a rule.** The first of `ignore`, `error`, `warning`, `info` and `style` that names the rule counts,
  wherever it is. So `--info DL3006` changes nothing if the config file has DL3006 under `error`.
- **The format of a label.** The environment wins, then the config file, and then `--require-label`.
