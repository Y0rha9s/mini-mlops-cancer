#!/usr/bin/env bash
set -e
mkdir -p ~/mini-mlops
cd ~/mini-mlops
export PATH="$HOME/.local/bin:$PATH"
if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
fi
uv --version
uv python install 3.12
uv venv --python 3.12 .venv
. .venv/bin/activate
uv pip install mlflow scikit-learn pandas
AIRFLOW_VERSION=2.10.5
PYTHON_VERSION=3.12
CONSTRAINT_URL="https://raw.githubusercontent.com/apache/airflow/constraints-${AIRFLOW_VERSION}/constraints-${PYTHON_VERSION}.txt"
uv pip install "apache-airflow==${AIRFLOW_VERSION}" --constraint "${CONSTRAINT_URL}"
python -c "import airflow, mlflow, sklearn; print('AIRFLOW', airflow.__version__, 'MLFLOW', mlflow.__version__, 'SKLEARN', sklearn.__version__)"
echo SETUP_DONE
