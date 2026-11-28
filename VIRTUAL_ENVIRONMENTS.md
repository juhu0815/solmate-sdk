# Python Virtual Environments

A virtual environment is an isolated Python setup for a project. Packages
installed in it, such as `websockets`, are kept separate from other projects
and your system Python.

## Create an environment

In VS Code, open the project folder and its integrated terminal, then run:

```bash
python3 -m venv .venv
```

This creates the environment in the project's `.venv` folder.

## Use it in VS Code

1. Open the Command Palette with **Cmd+Shift+P**.
2. Choose **Python: Select Interpreter**.
3. Select the Python interpreter in the project's `.venv` folder.

VS Code uses the selected interpreter for the project, and usually activates it
automatically in new integrated terminals.

To activate it manually in a macOS/Linux terminal:

```bash
source .venv/bin/activate
```

The terminal prompt will usually show `(.venv)` when it is active.

## Install project packages

With the environment active, install this project and its declared dependencies:

```bash
python -m pip install -e .
```

For example, check that `websockets` is available with:

```bash
python -c "import websockets; print(websockets.__version__)"
```

## Deactivate it

To stop using the environment in the current terminal, run:

```bash
deactivate
```

This does not delete the environment or change VS Code's selected interpreter.
To switch interpreters, use **Python: Select Interpreter** again.
