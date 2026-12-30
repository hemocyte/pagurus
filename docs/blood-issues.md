# Blood issues

Bugs and limits of Blood 0.0.28 found while writing Pagurus, each with an example and
the way around it. None of them have been reported to Blood. Limulus has
[a list of its own](https://github.com/hemocyte/limulus/blob/main/docs/blood-issues.md).

## Bugs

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
- **`yaml` reads whole numbers only up to 64 bits.** For a bigger one `as_i64` and `as_u64` return `.None`, and
  so does `as_f64` without a tag, as if it were text. hadolint takes any size. `config.is_int` in
  [value.blood](../packages/config/value.blood) looks at the text instead.
- **`str` can't have half a surrogate pair.** Haskell's `String` can. See
  `config-half-surrogate` in [known-differences.toml](known-differences.toml).
- **`from_utf8_lossy` replaces a whole broken sequence** with one U+FFFD. Haskell's `text`
  replaces each byte, which shows in error messages, so the Dockerfile parser decodes on its
  own.
- **`std.text.is_alphabetic` follows the `Alphabetic` property.** Haskell's `isAlpha` follows general
  categories, which leave out marks and some symbols. Limulus's package `unicode` has a table of those.
- **`std.sys.Fs.write` replaces a file** instead of writing into it, so links and read-only files don't stay
  what they are. [main.blood](../packages/pagurus/main.blood) opens the file and writes to it.
- **An open failure row can't be caught.** Code that takes a callback with `fails E` can pass a
  failure on but not handle it.
- **`blood profile --sample` needs `perf`**, which many systems don't allow. `--alloc` works without.
- **A capturing closure can't be kept in a variable**, only passed to a call.
