# NASL

Sublime Text 4 syntax highlighting for NASL, the Nessus Attack Scripting Language,
and for Nessus compliance audit files.

The NASL syntax follows the language as it is written today, with objects,
namespaces, array literals, and anonymous functions, and it is built around the
parts of NASL that a generic C-like grammar gets wrong: the two kinds of string,
`{` meaning either a block or an array, and words that are only keywords in some
positions. The audit syntax handles the tag-and-`key : value` structure of
`.audit` files, including the different quoting rules inside Windows checks.

Use Visual Studio Code? You can get [NASL for VS Code][vscode] (extension ID
`lanz.nasl`). Its grammars are ports of the syntaxes in this package.

[vscode]: https://github.com/lanz/vscode-nasl

## Contents

- [Supported files](#supported-files)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [What the NASL syntax understands](#what-the-nasl-syntax-understands)
- [What the audit syntax understands](#what-the-audit-syntax-understands)
- [Scopes for color schemes](#scopes-for-color-schemes)
- [Known limitations](#known-limitations)
- [Development](#development)
- [Issues](#issues)
- [License](#license)
- [Disclaimer](#disclaimer)

## Supported files

| Syntax | Extensions | Also detected by a first line of |
|---|---|---|
| **NASL** | `.nasl`, `.inc`, `.static` | `#%NASL_MIN_LEVEL` or `if (description)` |
| **TNS Audit** | `.audit` | `<check_type:` |

A third syntax, *TNS Audit (Windows)*, is hidden. The audit syntax embeds it for
the body of Windows checks, and you never need to choose it yourself.

## Requirements

Sublime Text 4, build 4075 or later. The syntaxes use version 2 of the
`sublime-syntax` format and syntax inheritance, which Sublime Text 3 doesn't
support.

The embedded regex, SQL, shell, and XML highlighting uses syntaxes that ship with
Sublime Text (*Regular Expressions*, *SQL*, *ShellScript*, and *XML*), so keep
those packages enabled.

## Installation

**Package Control:** open the Command Palette, run *Package Control: Install
Package*, and choose **NASL**.

If you have the older "Nasl" package from 2013 installed through Package Control,
you don't need to do anything. Package Control replaces it with this one the next
time it upgrades your packages.

**Manually:** clone this repository into your `Packages` directory
(*Preferences > Browse Packages...*) as a folder named `NASL`:

```sh
git clone https://github.com/lanz/sublime-nasl.git NASL
```

The folder name matters. The Windows audit syntax refers to
`Packages/NASL/TNS Audit.sublime-syntax`, and the tests refer to both syntaxes by
that path.

## Usage

Files open with the right syntax by extension or first line. To set one by hand,
choose **NASL** or **TNS Audit** from *View > Syntax*, or run *Set Syntax: NASL*
from the Command Palette.

| To | Use |
|---|---|
| Jump to a function, object, or namespace, or to an audit check | *Goto Symbol*, Ctrl+R (Cmd+R on macOS) |
| Find a function, object, or namespace anywhere in the project | *Goto Symbol in Project*, Ctrl+Shift+R (Cmd+Shift+R) |
| Jump to the definition of the name under the cursor | *Goto Definition*, F12 (Cmd+Alt+Down) |
| Toggle a line comment (`#` in both syntaxes) | Ctrl+/ (Cmd+/) |
| Toggle a block comment (`/* */`, NASL only) | Ctrl+Shift+/ (Cmd+Alt+/) |

In NASL, Goto Symbol lists named functions (including methods, constructors, and
`~destructors`), objects, and namespaces. In audit files it lists each check by its
`description`, so the list reads like the checks a scan reports. Sublime Text
indexes the same definitions across the folders you have open, which is what
*Goto Symbol in Project* and *Goto Definition* use, so a function defined in an
`.inc` file is one keystroke away from its call.

Indentation follows brackets in NASL, including the one-line body of a braceless
`if`, `else`, `for`, `foreach`, or `while`, and follows opening and closing tags in
audit files.

The package has no snippets, completions, or build system.

## What the NASL syntax understands

```nasl
include("example_utils.inc");

namespace lib {
  object counter : base::counter {
    var values;
    function counter() : super(_FCT_ANON_ARGS[0]) { this.values = {}; }
    public function add(name, value) { this.values[name] = value; }
  }
}

c = new lib::counter();
c.add(name:'port', value:{'tcp': [22, 443]});
if (banner =~ "^SSH-[0-9.]+-OpenSSH_([0-9.]+)")
  ver = pregmatch(pattern:"OpenSSH_([0-9.]+)", string:banner);
foreach (var k in keys(c.values)) display(k, '\n');
```

**Pure and impure strings.** A single-quoted string is "pure": escapes such as
`\n`, `\x41`, `\101`, and `\'` are expanded at compile time. The syntax highlights
each recognized escape and marks an unknown one (`'\q'`) as
`invalid.deprecated`. A double-quoted string is "impure": backslashes are kept as
they are and a double quote can't be escaped, so `"C:\Windows\"` is a complete
string. Strings may span lines.

**Blocks and array literals.** `{` opens a block in statement position and an
array literal in expression position: after `=` or a compound assignment, after
`return` and `case`, and inside parentheses, arguments, and lists. Array keys
(`{'key': 1, other: 'x', 3: l[0]}`) are scoped as keys, and `[1, 'two']` is a list
literal unless it directly follows a name or a closing bracket, where it's an
index. A missing semicolon ends the expression at the next statement keyword, so
one typo doesn't recolor the rest of the file.

**Colons.** `name:` is a named argument in a call, a key in an array literal, the
inheritance marker in `object Name : Base`, and the start of a superclass
constructor call in `function Name() : super(...)`. `::` is namespace
qualification, and a leading `::` (`::get_timeout()`) names the global scope.

**Contextual keywords.** `object`, `default`, `in`, `of`, and `var` are only keywords
where they can be. `in` and `of` are operators in `foreach (var x in list)` and
`for (var v of arr)`, but `var in, out;` declares two variables, and
`object = 5;` and `f(default:443)` use them as ordinary names.

**Declarations.** `namespace`, including qualified names such as
`namespace a::b`; `object`, with inheritance; `function`, with `public`,
`private`, `protected`, and `static` modifiers, reference parameters
(`&result`), and default values; anonymous functions; the variable
declarations `local_var`, `global_var`, `var`, and `const`; and `include` and
`include_if`.

**Calls and names.** The engine's builtin functions and constants are scoped as
`support.function.builtin` and `support.constant.builtin`, except when qualified
(`ns::close()` is the namespace's own function). Other calls, method calls
(`obj.add(`), function references (`@callback`, `@ns::callback`), and `new Name(...)`
have their own scopes, and ALL_CAPS names are scoped as constants.

**Regular expressions.** The double-quoted string after `=~` or `!~`, and after a
`pattern:`, `regex:`, or `re:` argument, is highlighted as a regex.

**Operators and directives.** `><` and `>!<` (substring match), `>>>` and `>>>=`,
`**`, `switch[=~] (x)` with its comparison operator, `#%NASL_MIN_LEVEL`,
`#pragma` lines, and `@param [type]` / `@return` tags in doc comments.

## What the audit syntax understands

An audit file looks like XML but isn't. Blocks are angle-bracket tags whose
attributes are written `name:"value"`, and the body of a check is a list of
`key : value` lines. See Tenable's public
[compliance checks reference](https://docs.tenable.com/nessus/compliance-checks-reference/)
for the format.

```
<check_type:"Unix">
<custom_item>
  type        : CMD_EXEC
  description : "Ensure the firewall service is enabled"
  cmd         : "systemctl is-enabled firewalld | awk '{print} END {if (NR == 0) print \"none\"}'"
  expect      : "^enabled$"
  reference   : "800-53|SC-7,CSF|PR.AC-5"
</custom_item>
</check_type>
```

- **Values:** quoted strings that may span lines, bare constants (`CMD_EXEC`,
  `CAN_NOT_BE_NULL`), `YES`/`NO`/`NULL`/`MIN`/`MAX`, numbers, `[MIN..MAX]` ranges,
  expressions joined with `||` and `&&`, and `@VARIABLE@` placeholders.
- **Embedded languages:** `regex`, `not_regex`, `expect`, `not_expect`, `context`,
  `regex_replace`, and `match` values, and `regex:"..."` inside a value, are
  highlighted as regexes. `sql_request` is highlighted as SQL, `cmd` as shell, and
  `xsl_stmt` as XML.
- **References:** `reference : "800-53|AC-2,CSF|PR.AC-1"` separates each framework
  from its control ID.
- **Commented metadata:** the `<ui_metadata>` tags inside the leading comment
  block are highlighted as tags.

**The Windows backslash rule.** Outside Windows checks, `\"` inside a
double-quoted string is an escaped quote. Windows audits write registry and file
paths with single backslashes, and the Windows parser keeps a backslash before a
quote as it is, so `reg_key : "HKLM\SOFTWARE\Microsoft\"` ends at its last quote.
A grammar that treated `\"` as an escape there would run the string on into the
next line and miscolor the rest of the file. So the body of a
`<check_type:"Windows">` block is handed to *TNS Audit (Windows)*, which inherits
everything from the audit syntax and changes only double-quoted strings.
Single-quoted strings still escape there, as in `'$x = \'Fail\''`.

## Scopes for color schemes

The syntaxes use standard scope names, so any color scheme works. A few scopes are
specific enough that you may want to style them:

| Scope | What it marks |
|---|---|
| `support.function.builtin.nasl`, `support.constant.builtin.nasl` | Engine builtins |
| `variable.other.constant.nasl` | ALL_CAPS names and `const` declarations |
| `invalid.deprecated.unknown-escape.nasl` | An unrecognized escape in a single-quoted string |
| `keyword.operator.substring.nasl` | `><` and `>!<` |
| `source.regexp.embedded.nasl`, `source.regexp.embedded.tnsaudit` | Regex strings |
| `variable.other.placeholder.tnsaudit` | `@VARIABLE@` placeholders |
| `entity.name.label.framework.tnsaudit`, `constant.other.control-id.tnsaudit` | The parts of a `reference` value |

To see the scope under the cursor, press Ctrl+Alt+Shift+P (Cmd+Alt+P on macOS).

## Known limitations

- **It's a syntax, not a language server.** There's no error checking, completion,
  or hover. *Goto Definition* comes from Sublime Text's symbol index, which matches
  by name: it offers every definition of that name in the project, not the one an
  `include` would actually load.
- **Builtins are recognized by name.** A function of your own with a builtin's name
  is colored as a builtin unless you call it with a namespace prefix. Library
  functions from `.inc` files are ordinary calls. The builtin lists may lag behind
  the engine.
- **Regex highlighting depends on context.** Only double-quoted strings in the
  positions listed above are treated as regexes. Single-quoted strings never are,
  because their escapes are expanded before the regex engine sees them, and
  neither is a pattern passed positionally or built up from pieces.
- **Block or array is decided by position.** The rules above cover the forms in
  real code, but an unusual layout can still put a `{` in the wrong context.
- **Audit embedding is by key.** SQL, shell, and XML are recognized only in
  double-quoted `sql_request`, `cmd`, and `xsl_stmt` values.
- **The Windows rule needs the tag on one line.** It applies when a
  `<check_type:"Windows...">` tag, with at most two more attributes, is on a single
  line.

## Development

| Path | What it is |
|---|---|
| `NASL.sublime-syntax` | The NASL syntax |
| `TNS Audit.sublime-syntax`, `TNS Audit (Windows).sublime-syntax` | The audit syntax and its Windows variant |
| `*.tmPreferences` | Comment and indentation settings |
| `tests/` | Syntax tests, one per syntax |
| `dev/data/` | The builtin function and constant lists, one name per line |
| `dev/update_lists.py` | Writes those lists into the `BEGIN GENERATED` block of `NASL.sublime-syntax` |
| `dev/nasl_syntax_test_runner.py` | A plugin that runs the syntax tests from a shell |
| `dev/make_corpus.py` | Turns real NASL or audit files into syntax tests that catch a context left open |

Package Control installs leave out `dev/` and `tests/`, so work from a clone
installed as `Packages/NASL` (see [Installation](#installation)).

**Tests.** The tests are standard Sublime syntax tests: each assertion line checks
the scopes of the line above it. Open a test file and press Ctrl+B to run it.
To run every test from a shell, copy `dev/nasl_syntax_test_runner.py` into
`Packages/User/` and run:

```sh
subl --command nasl_run_syntax_tests
```

The results are written to `nasl-syntax-tests.json` in your temp directory. The
plugin's docstring covers the variant for an elevated Sublime Text on Windows.

**Checking real files.** Syntax tests only check what you assert. To check that
the syntaxes never leave a block, string, or comment open, convert a folder of your
own `.nasl` or `.audit` files into tests and run them as a separate package:

```sh
python dev/make_corpus.py <Packages>/NaslCorpus path/to/files/*.nasl
subl --command "nasl_run_syntax_tests {\"package\": \"NaslCorpus\"}"
```

**Builtins.** Edit `dev/data/functions.txt` or `dev/data/constants.txt`, then run
`python dev/update_lists.py`. Don't edit the generated block in the syntax by hand.

The scripts need only Python 3. If you change a syntax, please make the same
change in [NASL for VS Code][vscode]. Its grammars are ports of these syntaxes,
and the two projects keep their tests and builtin lists in step.

## Issues

Report bugs and requests at
[github.com/lanz/sublime-nasl/issues](https://github.com/lanz/sublime-nasl/issues).
A few lines that highlight wrongly, with the scope you expected (from
Ctrl+Alt+Shift+P), make a bug easy to fix. Don't paste code you aren't allowed to
share; a minimal reproduction is better anyway.

## License

Copyright (C) 2027 [Lance Duvall](https://github.com/lanz).

Licensed under the [MIT License](https://github.com/lanz/sublime-nasl/blob/main/LICENSE).

## Disclaimer

This is an independent open source community project. It is not an official
Tenable product and is not affiliated with, sponsored by, endorsed by, or supported
by Tenable, Inc.

Tenable, Nessus, and other Tenable product names are trademarks or registered
trademarks of Tenable, Inc. Sublime Text and Visual Studio Code are trademarks of
their respective owners. Other names may be trademarks of their respective owners.
