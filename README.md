
# Monorepo Git Hooks Automation

A cross-platform Git Hooks automation system for managing builds and tests in a multi-technology monorepo.

The project demonstrates how developers can work with multiple applications in a single repository while automating application-specific validation through shared Git Hooks.

Instead of manually building and testing every application, the Git Hooks engine detects which applications have changed and executes only the relevant validations.

## Project Overview

This monorepo contains four demo applications:

| Layer | Application | Technology |
|---|---|---|
| Backend | `dotnet-api` | .NET |
| Backend | `fastapi` | Python / FastAPI |
| Frontend | `react` | React / Vite |
| Frontend | `angular` | Angular |

A centralized Python-based Git Hooks engine manages the validation process.

## Developer Setup

Follow these steps after cloning the repository to configure the shared Git Hooks.

### 1. Clone the Repository

```shell
git clone https://example.com/your-organization/your-repository.git
cd your-repository
```

### 2. Install Prerequisites

The Git Hooks setup requires:

| Tool | Purpose |
|---|---|
| Git | Version control and Git Hooks |
| uv | Python version and dependency management |

Install `uv` if it is not already available:

https://docs.astral.sh/uv/getting-started/installation/

Verify the installations:

```shell
git --version
uv --version
```

The setup script uses Python 3.12 through uv, so a separate system-wide Python installation is not required.

### 3. Configure Git Hooks

Run the root-level setup script:

```shell
uv run --no-project --python 3.12 setup.py
```

This single command configures the shared Git Hooks environment.

The setup script performs the following operations:

1. Checks the repository and required tools.
2. Checks whether the Git Hooks Python dependencies are already synchronized.
3. Skips dependency synchronization if everything is up to date.
4. Runs `uv sync` if dependencies are missing or outdated.
5. Installs the shared pre-commit hook.
6. Installs the shared pre-push hook.

The setup script does not install application-specific dependencies. Its responsibility is limited to configuring the Git Hooks automation.

### 4. Setup Completed

Once the script completes successfully, the repository is configured to execute the shared Git Hooks automatically.

Developers do not need to manually configure individual hooks for .NET, Python, React, or Angular.

## Application Prerequisites and Dependencies

The Git Hooks engine executes application-specific build and test commands. Developers must have the relevant application runtimes and dependencies available on their machines.

| Application | Required tools |
|---|---|
| .NET API | .NET SDK |
| FastAPI | Python and uv |
| React | Node.js and npm |
| Angular | Node.js and npm |

Install application dependencies when required.

**FastAPI**

```shell
uv sync --directory backend/fastapi
```

**React**

```shell
npm ci --prefix frontend/react
```

**Angular**

```shell
npm ci --prefix frontend/angular
```

The .NET SDK restores NuGet dependencies during build or through:

```shell
dotnet restore backend/dotnet-api/tests/DotnetApi.Tests
```

## How It Works

Two Git Hooks are configured:

### Pre-commit: Build Validation

- Detects files staged for commit.
- Identifies the affected applications.
- Builds only the affected applications.
- Blocks the commit if any build fails.

### Pre-push: Test Validation

- Detects changes included in the push.
- Identifies the affected applications.
- Executes tests only for affected applications.
- Blocks the push if any test fails.

## Workflow

```mermaid
flowchart TD
    Developer["Developer"] --> Commit["git commit"]
    Commit --> PreCommit["PRE-COMMIT"]
    PreCommit --> DetectCommit["Detect staged files"]
    DetectCommit --> IdentifyCommit["Identify affected applications"]
    IdentifyCommit --> Build["Build affected applications"]
    Build --> BuildPassed{"Build passed?"}
    BuildPassed -->|Yes| AllowCommit["Allow commit"]
    BuildPassed -->|No| BlockCommit["Block commit"]

    AllowCommit --> Push["git push"]
    Push --> PrePush["PRE-PUSH"]
    PrePush --> DetectPush["Detect pushed changes"]
    DetectPush --> IdentifyPush["Identify affected applications"]
    IdentifyPush --> Test["Test affected applications"]
    Test --> TestPassed{"Tests passed?"}
    TestPassed -->|Yes| AllowPush["Allow push"]
    TestPassed -->|No| BlockPush["Block push"]
```

## Repository Structure

```text
githooks-demo-project/
|-- backend/
|   |-- dotnet-api/
|   `-- fastapi/
|-- frontend/
|   |-- react/
|   `-- angular/
|-- devops/
|   `-- git-hooks/
|       `-- src/git_hooks/
|           |-- detector.py
|           |-- runner.py
|           `-- main.py
|-- setup.py
|-- .pre-commit-config.yaml
`-- README.md
```

## Daily Development Workflow

Once setup is complete, developers can use normal Git commands.

### Commit Changes

```shell
git add .
git commit -m "your commit message"
```

The pre-commit hook automatically:

1. Detects staged changes.
2. Identifies affected applications.
3. Executes their build commands.
4. Allows or blocks the commit based on the result.

### Push Changes

```shell
git push origin main
```

The pre-push hook automatically:

1. Detects the changes included in the push.
2. Identifies affected applications.
3. Executes their test commands.
4. Allows or blocks the push based on the result.

### Example

Suppose a developer modifies only:

```text
frontend/react/src/App.jsx
frontend/react/src/App.test.jsx
```

During commit:

- React build executes.
- .NET build is skipped.
- FastAPI build is skipped.
- Angular build is skipped.

During push:

- React tests execute.
- Unrelated applications are skipped.

This avoids unnecessary builds and tests across the monorepo.

## Application Commands

The following commands can also be executed manually from the repository root.

### .NET API

Build:

```shell
dotnet build backend/dotnet-api
```

Test:

```shell
dotnet test backend/dotnet-api/tests/DotnetApi.Tests
```

### FastAPI

Build or compile:

```shell
uv run --directory backend/fastapi --no-sync python -m compileall src
```

Test:

```shell
uv run --directory backend/fastapi --no-sync pytest
```

### React

Build:

```shell
npm run build --prefix frontend/react
```

Test:

```shell
npm run test --prefix frontend/react
```

### Angular

Build:

```shell
npm run build --prefix frontend/angular
```

Test:

```shell
npm run test --prefix frontend/angular -- --watch=false
```

## Git Hooks Engine

The centralized automation engine is located in:

```text
devops/git-hooks/src/git_hooks/
```

| File | Responsibility |
|---|---|
| `detector.py` | Detects changed files and identifies affected applications |
| `runner.py` | Executes application-specific build and test commands |
| `main.py` | Coordinates detection and execution |

### Run the Engine Manually

Build affected applications:

```shell
uv run --directory devops/git-hooks python -m git_hooks.main build
```

Test affected applications:

```shell
uv run --directory devops/git-hooks python -m git_hooks.main test
```

These commands are useful for debugging and validating the automation without creating a commit or push.

## Adding a New Application

The Git Hooks engine uses application directory mappings and command definitions.

### 1. Register the Directory

Add the application to `APPLICATIONS` in `detector.py`:

```python
APPLICATIONS = {
    "dotnet": "backend/dotnet-api/",
    "fastapi": "backend/fastapi/",
    "react": "frontend/react/",
    "angular": "frontend/angular/",
    "new-app": "services/new-app/",
}
```

### 2. Register the Commands

Add build and test commands to `COMMANDS` in `runner.py`:

```python
COMMANDS = {
    "new-app": {
        "build": ["your-build-command"],
        "test": ["your-test-command"],
    },
}
```

### 3. Register the Working Directory

Add the application directory to `APP_DIRECTORIES` in `runner.py`:

```python
APP_DIRECTORIES = {
    "new-app": "services/new-app",
}
```

Make sure the required runtime and dependencies are installed on developer machines.

## Important Notes

- Git Hooks run locally on the developer's machine.
- Run `setup.py` once after cloning the repository to configure the shared hooks.
- If the Git Hooks environment or hook configuration needs to be refreshed, run the setup command again.
- Application runtimes and dependencies must be available before their respective builds and tests can execute.
- The initial push may trigger validation of all tracked applications when the hook cannot identify a previous remote revision.
- Git Hooks provide an additional local validation layer. CI/CD pipelines should still perform authoritative validation.
- Git Hooks can be bypassed using `--no-verify`; this should not replace proper CI/CD checks.

## Troubleshooting

### Git Hooks Are Not Executing

Run the setup script again:

```shell
uv run --no-project --python 3.12 setup.py
```

### Git Hooks Dependencies Are Missing

Run:

```shell
uv sync --directory devops/git-hooks
```

### Application Dependencies Are Missing

FastAPI:

```shell
uv sync --directory backend/fastapi
```

React:

```shell
npm ci --prefix frontend/react
```

Angular:

```shell
npm ci --prefix frontend/angular
```

### Commit Is Blocked by an Unstaged Hook Configuration

Stage the configuration and retry the commit:

```shell
git add .pre-commit-config.yaml
git commit -m "your commit message"
```

### Git Hook Validation Fails

Run the engine manually to identify the failing application:

```shell
uv run --directory devops/git-hooks python -m git_hooks.main build
```

Or:

```shell
uv run --directory devops/git-hooks python -m git_hooks.main test
```

## Key Benefits

- Centralized Git Hooks configuration.
- One-command setup for new developers.
- Supports multiple programming languages and frameworks.
- Uses cross-platform Python subprocess execution.
- Builds and tests only affected applications.
- Reduces unnecessary validation time.
- Provides a consistent development workflow.

**Goal:** Developers should clone the repository, run one setup command to configure the shared Git Hooks, ensure their application prerequisites are available, and continue using their normal Git workflow. 🚀
