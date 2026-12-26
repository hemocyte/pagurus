# Blood issues

Bugs and limits of Blood 0.0.23 found while writing Hemolint, each with an example and
the way around it. None of them have been reported to Blood. Limulus has
[a list of its own](https://github.com/mschieller/limulus/blob/main/docs/blood-issues.md).

## Bugs

### A recursive function as a callback in its own cycle doesn't link

A recursive function that is passed to a function which also calls it back from within the
same cycle type checks, but fails to build with `[solve] unsupported link: bad_callback`.

```blood
namespace cb

pub struct P { pub pos: u64 = 0, pub depth: u64 = 0 }

pub fn P.nested<T>(mut p: P, body: (mut P) -> Option<T> from { body }) -> Option<T> {
    p.depth += 1
    let result = body(mut p)
    p.depth -= 1
    result
}

pub fn P.pair<T>(mut p: P, body: (mut P) -> Option<T> from { body }) -> Option<T> {
    body(mut p)?
    body(mut p)
}

pub fn expr(mut p: P) -> Option<u64> {
    p.pos += 1
    if p.pos < 5 { return p.nested(expr) }
    .Some(p.pos)
}

pub fn list(mut p: P) -> Option<u64> { p.pair(expr) }

test "a" {
    let p = P {}
    assert list(mut p) == Option<u64>.Some(6)
}
```

This matters for parsers, where a combinator such as `optional` takes a rule that leads back
to itself. Way around it: mark the combinators `@inline`, and call the callback at one
place in each. The parser for Dockerfiles does that in
[engine.blood](../packages/dockerfile/engine.blood).

### `yaml` accepts `%YAML` followed by something else

`%YAML.2` should be refused, because a directive that starts with the name `YAML` needs a
space and a version after it. The bundled `yaml` package takes it for an unknown directive
and ignores it. `config.bad_directive` in [value.blood](../packages/config/value.blood)
checks for it first.

### `yaml` accepts a byte order mark inside plain text

YAML 1.2 allows U+FEFF only at the start of a document and in quotes. The `yaml` package
keeps it as part of a plain scalar. `config.scalar_at` refuses it.

## Limits

These work as documented but needed a way around them.

- **`yaml` reads only UTF-8.** YAML also allows UTF-16 and UTF-32, and hadolint reads
  them. [encoding.blood](../packages/config/encoding.blood) converts them first.
- **`str` can't have half a surrogate pair.** Haskell's `String` can. See
  `config-half-surrogate` in [known-differences.toml](known-differences.toml).
- **`from_utf8_lossy` replaces a whole broken sequence** with one U+FFFD. Haskell's `text`
  replaces each byte, which shows in error messages, so the Dockerfile parser decodes on its
  own.
- **`Char.is_alphabetic` follows the `Alphabetic` property.** Haskell's `isAlpha` follows general
  categories, which leave out marks and some symbols. Limulus's package `unicode` has a table of those.
- **`std.sys.Fs.write` replaces a file** instead of writing into it, so links and read-only files don't stay
  what they are. [main.blood](../packages/hemolint/main.blood) opens the file and writes to it.
- **An open failure row can't be caught.** Code that takes a callback with `fails E` can pass a
  failure on but not handle it.
- **`blood profile --sample` needs `perf`**, which many systems don't allow. `--alloc` works without.
- **A capturing closure can't be kept in a variable**, only passed to a call.
