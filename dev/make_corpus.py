"""Turn real NASL or audit files into syntax tests that catch leaking contexts.

Run:  python dev/make_corpus.py <output dir> <file>...

Each input becomes <output dir>/syntax_test_<n>_<name>, a copy of the file with
assertions added:

  - NASL: after every line that is exactly "}" (the end of a top-level block),
    that the brace closes a block and leaves at most one block open
  - audit: after every line that starts with a closing tag, that the tag is a
    tag and not text inside a string that never ended
  - at the end of the file, that nothing at all is left open

A failure points at the first top-level block after which the grammar's state
went wrong. Put the output directory in Packages/ as its own package and run
the tests with:  subl --command "nasl_run_syntax_tests {\\"package\\": \\"<dir name>\\"}"

The assertion lines use the comment token #%% so that a real comment line such as
"// @param" or "# @param" is never read as a symbol assertion.

Copyright (C) 2027 Lance Duvall
SPDX-License-Identifier: MIT
Project: <https://github.com/lanz/sublimetext-nasl>
Licensed under the MIT License.
See LICENSE, or <https://opensource.org/license/mit>.
"""
import io
import os
import re
import sys

MAX_BYTES = 4 * 1024 * 1024

SYNTAXES = {
    '.audit': 'Packages/NASL/TNS Audit.sublime-syntax',
}
DEFAULT_SYNTAX = 'Packages/NASL/NASL.sublime-syntax'

# closing tags of the audit structure itself; other closing tags (</span>,
# </xsl:for-each>) appear inside multi-line strings
AUDIT_CLOSERS = re.compile(
    r'^\s*</(?:check_type|group_policy|custom_item|item|report|if|then|else'
    r'|condition|user|acl|\w+_acl)\s*>\s*$')


def convert(path):
    syntax = SYNTAXES.get(os.path.splitext(path)[1], DEFAULT_SYNTAX)
    with io.open(path, 'rb') as fh:
        data = fh.read()
    if len(data) > MAX_BYTES or b'\0' in data:
        return None
    text = data.decode('utf-8', 'replace').replace('\r\n', '\n').replace('\r', '\n')
    out = ['#%% SYNTAX TEST "{}"'.format(syntax)]
    for line in text.split('\n'):
        if line.lstrip().startswith('#%%'):
            line = '# ' + line
        out.append(line)
        if line == '}' and syntax == DEFAULT_SYNTAX:
            out.append('#%% <- punctuation.section.block.end - meta.block meta.block')
        elif syntax != DEFAULT_SYNTAX and AUDIT_CLOSERS.match(line):
            # a closing tag must be a tag, not text inside a runaway string
            col = len(line) - len(line.lstrip())
            if col == 0:
                out.append('#%% <- punctuation.definition.tag.begin - string - comment')
            elif col >= 3:
                out.append('#%%' + ' ' * (col - 3) + '^ punctuation.definition.tag.begin - string - comment')
    if syntax == DEFAULT_SYNTAX:
        out.append('corpus_end;')
        out.append('#%% <- variable.other - meta - string - comment.block')
    else:
        out.append('</corpus_end>')
        out.append('#%% <- meta.tag - meta.mapping - string')
    return '\n'.join(out) + '\n'


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    paths = sys.argv[2:]
    # @list.txt reads the inputs from a file, one path per line
    if len(paths) == 1 and paths[0].startswith('@'):
        with io.open(paths[0][1:], encoding='utf-8') as fh:
            paths = [line.strip() for line in fh if line.strip()]
    written = skipped = 0
    for n, path in enumerate(paths):
        test = convert(path)
        if test is None:
            skipped += 1
            continue
        name = 'syntax_test_%05d_%s' % (n, os.path.basename(path))
        with io.open(os.path.join(outdir, name), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(test)
        written += 1
    print('wrote %d tests, skipped %d large or binary files' % (written, skipped))


if __name__ == '__main__':
    main()
