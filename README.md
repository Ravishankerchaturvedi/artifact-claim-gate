# artifact-claim-gate

[![tests](https://github.com/example/artifact-claim-gate/actions/workflows/tests.yml/badge.svg)](https://github.com/example/artifact-claim-gate/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

**Catch restricted names in generated artifacts before they become public.**

## Problem

Generated documents can accidentally carry names that are only safe inside a private workflow. A small, reviewable denylist check makes that publication boundary explicit without sending the artifact anywhere.

## Install

```bash
pip install -e .[test]
```

## Quickstart

```bash
artifact-claim-gate --config examples/config.json examples/public-artifact.md
echo $?
```

Real output, run on 2026-12-02:

```
$ artifact-claim-gate --config examples/config.json examples/public-artifact.md
$ echo $?
0
```

The blocked case is also observable from the example fixture:

```bash
artifact-claim-gate --config examples/config.json examples/restricted-artifact.md
echo $?
```

Real blocked-case output, run on 2026-12-02:

```
$ artifact-claim-gate --config examples/config.json examples/restricted-artifact.md
examples/restricted-artifact.md:3: banned name matched: Internal Placeholder
$ echo $?
1
```

## How it works

The JSON config supplies a `banned_names` list, an optional `case_sensitive` boolean, and an optional `match_mode` (`substring` by default or `whole_word`). Each supplied UTF-8 text file is scanned line by line; matches print the path, line number, and configured name. The tool performs no network requests, does not modify files, and does not infer names that are not in the config.

## Use it with AI agents

Run the gate after an agent writes an artifact and before publishing it:

```bash
artifact-claim-gate --config config.json report.md
```

Branch on the real exit codes: `0` means clear, `1` means a configured name matched and publication must stop, and `2` means the config or input could not be read. An agent should fix or discard the artifact, never hide a match.

## Limits

- Matching is literal substring or whole-word matching, not entity resolution or fuzzy matching.
- The tool reads UTF-8 text; binary files and other encodings are outside its scope.
- A denylist is only as complete as the names supplied by its owner.
- Matching is not a substitute for human privacy review.

## About

Built by Ravi Shanker Chaturvedi at RAD Media, Mumbai. This project comes from a generic need to keep configurable restricted claims out of public artifacts; we build AI systems for growing businesses. Questions, bugs or a custom build: open an issue.
