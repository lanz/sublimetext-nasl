"""Run the package's syntax tests from outside Sublime Text.

Sublime Text has no headless test runner, so this plugin runs the tests for a
shell, in either of two ways:

  - a command:  subl --command nasl_run_syntax_tests
                subl --command "nasl_run_syntax_tests {\"package\": \"NaslCorpus\"}"
  - a request file: write nasl-syntax-tests.request in the system temp directory,
    optionally holding {"package": "NaslCorpus"}, then copy or touch this file in
    Packages/User/. Sublime Text reloads the plugin, which finds the request,
    runs the tests and deletes it. Use this when Sublime Text runs elevated,
    since Windows drops subl's messages to an elevated process.

It runs every syntax_test_* file under Packages/<package> (NASL by default) and
writes the results to nasl-syntax-tests.json in the system temp directory:

    {"finished": <epoch>, "assertions": N, "failures": [...], "tests": [...],
     "slowest": [[seconds, test], ...]}

HOW TO RUN

  1. Link or copy this repository into Packages/ as a folder named NASL.
  2. Copy this file into Packages/User/ (Preferences > Browse Packages...).
  3. Trigger the tests as above, then read the JSON file. Delete the copy from
     Packages/User/ when you are done.

Sublime Text recompiles a syntax a moment after its file changes, so give it a
second or two after editing before running the tests.

Copyright (C) 2027 Lance Duvall
SPDX-License-Identifier: MIT
Project: <https://github.com/lanz/sublimetext-nasl>
Licensed under the MIT License.
See LICENSE, or <https://opensource.org/license/mit>.
"""
import json
import os
import tempfile
import time

import sublime
import sublime_api
import sublime_plugin

RESULTS = os.path.join(tempfile.gettempdir(), 'nasl-syntax-tests.json')
REQUEST = os.path.join(tempfile.gettempdir(), 'nasl-syntax-tests.request')


def run_tests(package='NASL'):
    prefix = 'Packages/%s/' % package
    tests = [
        t for t in sublime.find_resources('syntax_test_*')
        if t.startswith(prefix)
    ]
    total = 0
    failures = []
    timings = []
    for test in tests:
        started = time.time()
        assertions, output = sublime_api.run_syntax_test(test)
        timings.append([round(time.time() - started, 3), test])
        total += assertions
        failures.extend(output)
    timings.sort(reverse=True)
    with open(RESULTS, 'w', encoding='utf-8') as fh:
        json.dump({
            'finished': time.time(),
            'tests': tests,
            'assertions': total,
            'failures': failures,
            'slowest': timings[:10],
        }, fh, indent=2)


class NaslRunSyntaxTestsCommand(sublime_plugin.ApplicationCommand):
    def run(self, package='NASL'):
        run_tests(package)


def _serve_request():
    if not os.path.exists(REQUEST):
        return
    with open(REQUEST, encoding='utf-8') as fh:
        text = fh.read().strip()
    os.remove(REQUEST)
    run_tests(json.loads(text).get('package', 'NASL') if text else 'NASL')


def plugin_loaded():
    # give Sublime Text time to finish indexing the packages it just found
    sublime.set_timeout(_serve_request, 3000)
