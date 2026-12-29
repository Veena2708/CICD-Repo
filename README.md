# Static Website CI — Jenkins Build & Verification

A small CI training repository that demonstrates how to validate, test, package, and smoke-test a static website before a release. The new release target is an original, self-contained checklist demo under `site/`.

**Stack:** Jenkins declarative pipeline · Python 3 · Node.js · HTML · CSS · JavaScript

## Overview

The demonstration page is a manual release-readiness checklist; it does not connect to Jenkins or show actual pipeline status. It has no external libraries, audio, copyrighted media, accounts, or credentials.

The original repository was a music-site template used for CI practice. Its root HTML, JavaScript, CSS and image files remain unchanged for historical reference. They are **not** the release target or part of the generated artifact. The repository does not include the songs/covers referenced by that legacy template; this change does not download or restore them. Earlier documentation referenced the SpotifycloneWeb/Say_Music projects; verify the upstream license and third-party asset permissions before any reuse or redistribution of the legacy source. Do not deploy the repository root.

## Architecture

```text
Git checkout
     |
     v
Python structural/package tests + Node.js checklist tests
     |
     v
Allowlisted site/ assets -> dist/ + SHA-256 manifest
     |
     v
Manifest verification + ephemeral HTTP smoke test
     |
     v
Archive verified static build in Jenkins
```

## Run locally

Use Python 3.10+ and Node.js 20+ with their standard libraries; no npm or pip install is needed.

```bash
git clone https://github.com/Veena2708/CICD-Repo.git
cd CICD-Repo
python3 -m unittest discover -s tests -p "test_*.py" -v
node --test tests/checklist.test.js
python3 scripts/build.py
python3 scripts/smoke.py
```

Preview the **packaged** website with:

```bash
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open http://localhost:8000/. Stop the server with Ctrl+C.

## Jenkins pipeline

Create a Jenkins Pipeline or Multibranch Pipeline job with SCM pointed at this repository and script path `Jenkinsfile`. The chosen Linux agent must have Python 3.10+, Node.js 20+, Git, and standard Pipeline/Artifact Archiver capabilities.

| Stage | What it does |
| --- | --- |
| Validate and test | Checks source structure, resource references, package behavior, and checklist state. |
| Package static artifact | Copies only three explicit website files into `dist/` and writes their hashes to `manifest.json`. Rebuilds the generated output directory. |
| Local HTTP smoke test | Confirms the exact artifact set and SHA-256 hashes, then serves the build on an ephemeral loopback port and checks all four HTTP responses. |
| Archive | Archives and fingerprints the build files only after successful stages. |

There is no deployment stage, registry push, remote SSH command, or infrastructure change. For an actual CD workflow, deploy only a reviewed `dist/` artifact to an authorized static host through a separately configured release job and provide credentials through Jenkins' secret management. Never commit access keys.

## Structure

```text
CICD-Repo/
├── site/
│   ├── index.html          # Original manual release checklist
│   ├── styles.css
│   └── app.js
├── scripts/
│   ├── build.py            # Allowlisted static packaging and manifest
│   └── smoke.py            # Artifact integrity and local HTTP checks
├── tests/
│   ├── test_build.py       # Python regression tests
│   └── checklist.test.js   # Dependency-free Node.js tests
├── Jenkinsfile             # Actual build/test/archive stages
├── dist/                   # Generated and ignored
└── ...                     # Historical template files (excluded from build)
```

## Validation and limitations

The local review passed seven Python tests, three Node.js tests and four additional HTTP artifact smoke checks. Tests cover a clean rebuild, deterministic hashes, rejecting unexpected external HTML resource references, missing inputs, tampering, symlink destinations, progress and reset behavior (with DOM doubles).

The HTTP smoke test verifies bytes and transport, not browser rendering, accessibility conformance, or actual Jenkins execution. Jenkins and real visual browser tests remain pending. No CI server run, successful production deployment or security certification is claimed.
