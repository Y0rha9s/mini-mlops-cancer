#!/usr/bin/env bash
export PATH="$HOME/.local/bin:$PATH"
cd ~/mini-mlops
uv venv --python 3.12 .venv-mlflow
. .venv-mlflow/bin/activate
uv pip install mlflow
python -c "import sqlalchemy, mlflow; print('SQLALCHEMY', sqlalchemy.__version__, 'MLFLOW', mlflow.__version__)"
echo UI_ENV_DONE
