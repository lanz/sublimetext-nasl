# NASL

Sublime Text 4 syntax highlighting for NASL, the Nessus Attack Scripting Language
(`.nasl`, `.inc`, `.static`), and for Nessus compliance audit files
(`.audit`).

It covers modern NASL, including objects, namespaces and array literals. It also
highlights the engine's builtin functions and constants, and regular expressions
inside strings. Functions, objects and namespaces show up in Goto Symbol. So do
the check descriptions in audit files.

This is an independent project. It isn't made, endorsed or supported by Tenable,
and Nessus is a trademark of Tenable, Inc.

## Development

The grammars are `NASL.sublime-syntax` and `TNS Audit.sublime-syntax`, with tests
in `tests/`. To run a test, open it in Sublime Text and press Ctrl+B. The builtin
function and constant lists are generated from `dev/data/` by
`dev/update_lists.py`. Each script in `dev/` explains its use in its docstring.

## Issues

Submit a ticket here https://github.com/lanz/sublimetext-nasl/issues
