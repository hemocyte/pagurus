---
title: Pagurus
description: Finds mistakes and bad practices in Dockerfiles, and in the shell scripts of their RUN instructions.
---

Pagurus is a port of [hadolint](https://github.com/hadolint/hadolint) 2.17.0 to
[Blood](https://blood-lang.org). It gives the same findings, in the same formats, with the same options, in a
[fraction of the time and memory](speed.mdx).

A Dockerfile such as this one

```dockerfile title="Dockerfile"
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

[Install it](install.mdx), and then see how to [use it](use.md).

> [!NOTE]
> Coming from hadolint? Your config files, `# hadolint` comments and `HADOLINT_` variables keep working. The
> [differences](differences.md) are few.

## One program

Pagurus is one program that needs nothing else. The `SC` findings come from
[Limulus](https://github.com/hemocyte/limulus), a port of [ShellCheck](https://www.shellcheck.net), which is
built in.

It's named after the hermit crab, which lives in a container and inspects it before moving in.

## Not an official project

The rules, their messages and most of the design are the work of the contributors to hadolint and ShellCheck.
Pagurus isn't an official project of either, so please
[report problems with it here](https://github.com/hemocyte/pagurus/issues) and not there. It's licensed under
the GPL, version 3, like both. The [README](https://github.com/hemocyte/pagurus#license-and-credits) has all
credits, and the [changelog](https://github.com/hemocyte/pagurus/blob/main/CHANGELOG.md) what's new in each
version.
