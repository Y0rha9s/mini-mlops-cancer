from datetime import datetime
from airflow import DAG
from airflow.operators.python import PythonOperator

def cargar_datos():
    from sklearn.datasets import load_breast_cancer
    data = load_breast_cancer(as_frame=True)
    print(f"Filas y columnas: {data.frame.shape}")

def dividir_datos():
    from sklearn.datasets import load_breast_cancer
    from sklearn.model_selection import train_test_split
    X, y = load_breast_cancer(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"Entrenamiento: {X_train.shape}, prueba: {X_test.shape}")

def entrenar_modelo(modelo, nombre_run):
    import mlflow
    import mlflow.sklearn
    from sklearn.datasets import load_breast_cancer
    from sklearn.metrics import accuracy_score
    from sklearn.model_selection import train_test_split
    X, y = load_breast_cancer(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    mlflow.set_tracking_uri("sqlite:////home/fraca/mini-mlops/mlflow.db")
    mlflow.set_experiment("cancer_mama")
    with mlflow.start_run(run_name=nombre_run):
        modelo.fit(X_train, y_train)
        acc = accuracy_score(y_test, modelo.predict(X_test))
        mlflow.log_param("modelo", nombre_run)
        mlflow.log_metric("accuracy", acc)
        mlflow.sklearn.log_model(modelo, "model", skops_trusted_types=["sklearn.tree._tree.Tree"])
    print(f"{nombre_run} accuracy {acc}")
    return acc

def entrenar_logreg():
    from sklearn.linear_model import LogisticRegression
    return entrenar_modelo(LogisticRegression(C=1.0, max_iter=5000), "logreg_dag")

def entrenar_random_forest():
    from sklearn.ensemble import RandomForestClassifier
    return entrenar_modelo(RandomForestClassifier(n_estimators=100, random_state=42), "random_forest_dag")

def elegir_mejor(ti):
    acc_lr = ti.xcom_pull(task_ids="entrenar_logreg")
    acc_rf = ti.xcom_pull(task_ids="entrenar_random_forest")
    mejor = "logreg" if acc_lr >= acc_rf else "random_forest"
    print(f"logreg: {acc_lr}, random_forest: {acc_rf}, mejor: {mejor}")

with DAG(
    dag_id="mini_mlops",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
) as dag:
    t1 = PythonOperator(task_id="cargar_datos", python_callable=cargar_datos)
    t2 = PythonOperator(task_id="dividir_datos", python_callable=dividir_datos)
    t3 = PythonOperator(task_id="entrenar_logreg", python_callable=entrenar_logreg)
    t4 = PythonOperator(task_id="entrenar_random_forest", python_callable=entrenar_random_forest)
    t5 = PythonOperator(task_id="elegir_mejor", python_callable=elegir_mejor)
    t1 >> t2
    t2 >> [t3, t4]
    [t3, t4] >> t5
