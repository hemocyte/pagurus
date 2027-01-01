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
| `# hadolint global ignore=DL3059` | Turns a rule off in the whole file, wherever the comment is |
| `# hadolint stage ignore=DL3059` | Turns a rule off in the stage whose `FROM` is on the next line |
| `# hadolint ignore=DL3008,SC2086` | Turns rules off for the instruction on the next line |
| `# hadolint shell=/bin/bash` | Names the shell that runs the scripts after it, in this stage and in those built on it. Before the first `FROM`, it's for all stages |

The next line really is the next one. An empty line or another comment between them makes the comment do
nothing.

Put commas between several rules. If you want to say why, put another `#` in front, as in
`# hadolint ignore=DL3008 # the mirror has one version`. Without that, the comment does nothing.

`--disable-ignore-pragma` makes Pagurus skip the comments that turn rules off,
for example to see everything that's hidden.
