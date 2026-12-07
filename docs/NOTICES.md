# Dependencies and notices

Original MindDebugger code uses the MIT license. Each upstream component retains its own license. Version-locked manifests are in [frontend/package-lock.json](../frontend/package-lock.json) and [backend/requirements.lock](../backend/requirements.lock).

| Distributed component | Upstream | License/notice |
|---|---|---|
| React, React DOM, Scheduler | [React repository](https://github.com/facebook/react) | [React](third-party/REACT.txt), [React DOM](third-party/REACT-DOM.txt), [Scheduler](third-party/SCHEDULER.txt) |
| Pyodide 0.27.7 browser runtime | [Release sources](https://github.com/pyodide/pyodide/tree/0.27.7) | Unmodified runtime assets from the published npm distribution, [MPL 2.0](third-party/PYODIDE.txt) |
| CPython | [CPython sources](https://github.com/python/cpython) | [Python license and historical notices](third-party/CPYTHON.txt) |
| FastAPI, Starlette, Pydantic, Uvicorn, OpenAI Python SDK, HTTP clients | See installed wheel metadata and license files | Upstream notices remain in the installed Python distributions |
| Docker base images, Debian libseccomp, Linux system libraries | Official Node and Python images and Debian packages | Base-image notices remain in the container filesystem |

Vite, TypeScript and npm build the frontend. Playwright and its Chromium distribution are development/CI tools used for real browser verification and recording. The browser application uses native text and CSS; no stock graphic dataset is bundled. The static demo serves the license files under its licenses directory.

The benchmark uses project-authored synthetic fixtures. It contains no scraped human learner dataset. The master specification and architecture choices came from the owner. [AI use and event-period contributions](AI_USAGE.md).
