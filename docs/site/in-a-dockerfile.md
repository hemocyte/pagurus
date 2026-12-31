---
title: In a Dockerfile
description: Comments that turn rules off for a file or an instruction, or name the shell.
---

Comments that start with `# hadolint` change what Pagurus does with one Dockerfile.

```dockerfile title="Dockerfile"
# hadolint global ignore=DL3059
# hadolint shell=/bin/bash
FROM debian:12
# hadolint ignore=DL3008,SC2086
RUN apt-get install $PACKAGES
```

| Comment | What it does |
| --- | --- |
| `# hadolint global ignore=DL3059` | Turns a rule off in the whole file |
| `# hadolint ignore=DL3008,SC2086` | Turns rules off for the next instruction |
| `# hadolint shell=/bin/bash` | Names the shell that runs the scripts |

Put commas between several rules. `--disable-ignore-pragma` makes Pagurus skip the comments that turn rules off,
for example to see everything that's hidden.
