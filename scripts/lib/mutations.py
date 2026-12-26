"""Random changes of Dockerfiles, to find what the corpus doesn't have."""
import re

PIECES = [
    b"FROM ", b"FROM scratch\n", b"FROM debian:12 AS build\n", b"FROM --platform=linux/amd64 a@sha256:1 AS b\n",
    b"RUN ", b"RUN <<EOF\n", b"EOF\n", b"RUN [\"a\", \"b\"]\n", b"ONBUILD ", b"COPY --from=build a b\n", b"COPY ", b"ADD ",
    b"ADD --chown=a:b --chmod=1 x y/\n", b"ENV a=b c=\"d e\"\n", b"ENV a b c\n", b"ENV ", b"ARG x\n", b"ARG x=1\n",
    b"LABEL a=b\n", b"LABEL ", b"EXPOSE 80/tcp 90-100 $x\n", b"USER a:b\n", b"USER 0\n", b"WORKDIR /a\n", b"WORKDIR a\n",
    b"VOLUME /a\n", b"CMD ", b"ENTRYPOINT ", b"SHELL [\"/bin/bash\", \"-c\"]\n", b"SHELL [\"pwsh\"]\n", b"STOPSIGNAL 9\n",
    b"HEALTHCHECK --interval=5s CMD x\n", b"HEALTHCHECK NONE\n", b"MAINTAINER a\n", b"# hadolint ignore=DL3008\n",
    b"# hadolint global ignore=DL3059,SC2086\n", b"# hadolint shell=/bin/bash\n", b"# escape=`\n", b"# syntax=a\n",
    b"# comment\n", b"\\\n", b"\\", b"`", b"\n", b"\r\n", b" ", b"\t", b"\"", b"'", b"$", b"${", b"}", b"(", b")", b"|", b"&&",
    b"||", b";", b"<", b">", b"[", b"]", b",", b"=", b":", b"@", b"/", b"--", b"-", b"#", b"\0", b"\xc3\xa9", b"\xe2\x82",
    b"\xef\xbb\xbf", b"\xf0\x9f\x98\x80", b"$x", b"${x:-y}", b"$(ls)", b"`ls`", b" && ", b"; ", b" | ",
    b"--mount=type=cache,target=/var/cache/apt ", b"--network=none ", b"--security=insecure ", b"--from=0 ",
    b"apt-get install -y curl", b"apt-get update", b"rm -rf /var/lib/apt/lists/*", b"apk add --no-cache x", b"pip install x",
    b"npm install x", b"yum install -y x", b"cd /x", b"sudo x", b"wget x", b"curl x", b"--no-install-recommends", b"=1.0",
    b"gem install x", b"go install x@latest", b"useradd -u 9999999 x", b"ln -s /bin/bash /bin/sh", b"set -o pipefail",
]


def mutate(rng, files):
    data = rng.choice(files)
    for _ in range(rng.choice([1, 1, 1, 2, 3, 5])):
        at = rng.randint(0, len(data))
        lines = data.splitlines(keepends=True)
        way = rng.randrange(10)
        if way == 0:
            data = data[:at] + rng.choice(PIECES) + data[at:]
        elif way == 1:
            data = data[:at] + data[at + rng.randint(1, 4):]
        elif way == 2:
            data = data[:at] + data[at + rng.randint(1, 60):]
        elif way == 3 and lines:
            i = rng.randrange(len(lines))
            lines.insert(rng.randint(0, len(lines)), lines[i])
            data = b"".join(lines)
        elif way == 4 and lines:
            del lines[rng.randrange(len(lines))]
            data = b"".join(lines)
        elif way == 5:
            # A line of another file.
            other = rng.choice(files).splitlines(keepends=True) or [b"\n"]
            lines.insert(rng.randint(0, len(lines)), rng.choice(other))
            data = b"".join(lines)
        elif way == 6:
            words = list(re.finditer(rb"[^\s]+", data))
            if words:
                word = rng.choice(words)
                data = data[:word.start()] + rng.choice(PIECES) + data[word.end():]
        elif way == 7:
            data = re.sub(rb"(?m)^(?=(RUN|COPY|ADD|USER|WORKDIR|ENV|LABEL|CMD|ENTRYPOINT|EXPOSE)\b)", b"ONBUILD ", data,
                          count=rng.randint(1, 5))
        elif way == 8:
            # Bytes that are rarely valid in any encoding.
            some = [0xc0, 0xc2, 0xe0, 0xe2, 0xed, 0xf0, 0xf4, 0xf5, 0xff, 0xfe, 0x80, 0x90, 0xa0, 0xbf, 0x00, 0xd8, 0x20]
            data = data[:at] + bytes(rng.choice(some) for _ in range(rng.randint(1, 6))) + data[at:]
        else:
            data = data.replace(b"\n", b"\r\n") if rng.random() < 0.5 else data[:at]
    return data[:200_000]
