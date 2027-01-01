---
title: Environment variables
description: The settings that Pagurus takes from the environment.
---

They have the same names as those of hadolint. The [config file](config-file.md) and the command line win over
them, except for [levels of rules and formats of labels](config-file.md#what-wins).

| Variable | Option | Value |
| --- | --- | --- |
| `HADOLINT_FAILURE_THRESHOLD` | `--failure-threshold` | `error`, `warning`, `info`, `style`, `ignore` or `none` |
| `HADOLINT_FORMAT` | `--format` | A list of [formats](formats.md) |
| `HADOLINT_IGNORE` | `--ignore` | A list of rules |
| `HADOLINT_OVERRIDE_ERROR` | `--error` | A list of rules |
| `HADOLINT_OVERRIDE_WARNING` | `--warning` | A list of rules |
| `HADOLINT_OVERRIDE_INFO` | `--info` | A list of rules |
| `HADOLINT_OVERRIDE_STYLE` | `--style` | A list of rules |
| `HADOLINT_TRUSTED_REGISTRIES` | `--trusted-registry` | A list of registries |
| `HADOLINT_REQUIRE_LABELS` | `--require-label` | A list such as `maintainer:email,version:semver` |
| `HADOLINT_STRICT_LABELS` | `--strict-labels` | On or off |
| `HADOLINT_DISABLE_IGNORE_PRAGMA` | `--disable-ignore-pragma` | On or off |
| `HADOLINT_NOFAIL` | `--no-fail` | On or off |
| `HADOLINT_VERBOSE` | `--verbose` | On or off |
| `NO_COLOR` | `--no-color` | Any value turns colors off |

A list has commas between the items, without spaces. `1`, `y`, `on`, `true` and `yes` mean on, in small or large
letters, and anything else means off.
