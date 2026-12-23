# Mini proyecto MLOps: clasificación de cáncer de mama con Airflow y MLflow

Proyecto personal de aprendizaje. No es un sistema médico y no reemplaza un diagnóstico.

## Problema
Clasificar tumores de mama como malignos o benignos a partir de medidas de células, usando un dataset público de scikit-learn.

## Dataset
- `load_breast_cancer` de scikit-learn
- 569 registros y 30 características numéricas
- Clases: malignant y benign
- División: 80% entrenamiento (455 registros) y 20% prueba (114), con `random_state=42` y estratificación

## Stack
- Apache Airflow 2.10.5: orquesta las tareas del pipeline
- MLflow 3.19.0: registra parámetros, métricas y modelos
- scikit-learn 1.10.0
- Python 3.12, en WSL 2 con Ubuntu


## Pipeline
El DAG `mini_mlops` de Airflow tiene cinco tareas:
1. `cargar_datos`: carga el dataset y muestra su tamaño.
2. `dividir_datos`: separa entrenamiento y prueba.
3. `entrenar_logreg`: entrena regresión logística y registra la corrida en MLflow.
4. `entrenar_random_forest`: entrena un random forest y registra la corrida en MLflow.
5. `elegir_mejor`: compara las dos accuracy y muestra el mejor modelo.

Orden de ejecución: `cargar_datos` → `dividir_datos` → (`entrenar_logreg` y `entrenar_random_forest` en paralelo) → `elegir_mejor`.

![Graph del DAG](dag_graph.png)

Todas las corridas se guardan en el experimento `cancer_mama` de MLflow.

**Nota:** el random forest necesitó aceptar el tipo `sklearn.tree._tree.Tree` con `skops_trusted_types`, porque el modelo se entrenó localmente. Sin esa opción, MLflow bloquea el guardado por seguridad.

## Resultados
Comparé dos modelos con la misma división de datos y medí la accuracy sobre los 114 registros de prueba.

| Modelo | Accuracy | Estado en MLflow |
|---|---|---|
| Regresión logística (`logreg_dag`) | 0.9649 | Finalizada |
| Random forest (`random_forest_dag`) | 0.9561 | Finalizada |

**Mejor modelo: regresión logística**, con una diferencia de 0.0088 en accuracy.

![Comparación en MLflow](mlflow_comparacion.png)

*Corridas comparadas en MLflow. La corrida roja de random forest es un intento anterior que falló al guardar el modelo; su accuracy se registró antes del error.*

## Cómo ejecutarlo
Requisitos: Windows 11 con WSL 2 y Ubuntu.

1. **Instalar el entorno (solo la primera vez; si ya lo tienes, salta este paso).** Desde la carpeta del proyecto en Ubuntu:
```
cd /mnt/c/Users/fraca/OpenBot/Agents/agent-2d8e8708-691f-4d5c-8144-61b5d518531b/mini_proyecto_mlops
bash setup_ubuntu.sh
bash setup_mlflow_ui.sh
```
`setup_ubuntu.sh` crea `~/mini-mlops/.venv` con Airflow 2.10.5, MLflow 3.19.0 y scikit-learn. `setup_mlflow_ui.sh` crea `~/mini-mlops/.venv-mlflow` para la interfaz de MLflow. Van separados porque Airflow y MLflow piden versiones de SQLAlchemy que no son compatibles entre sí.

2. **Copiar el DAG a Airflow:**
```
cp mini_mlops_dag.py ~/airflow/dags/
```

3. **Iniciar Airflow:**
```
source ~/mini-mlops/.venv/bin/activate
export AIRFLOW_HOME=~/airflow
airflow standalone
```
Abre http://localhost:8080 con el usuario `admin`. La contraseña se genera al iniciar y queda en `~/airflow/standalone_admin_password.txt`.

4. **Ejecutar el DAG:** en Airflow, activa `mini_mlops` y pulsa ▶.

5. **Ver los resultados en MLflow.** En otra terminal:
```
source ~/mini-mlops/.venv-mlflow/bin/activate
mlflow ui --backend-store-uri sqlite:////home/fraca/mini-mlops/mlflow.db --port 5000
```
Abre http://localhost:5000 y busca el experimento `cancer_mama`.

**Nota:** este proyecto es de aprendizaje. El modelo no sirve para diagnosticar a personas.

