import mlflow
from mlflow.tracking import MlflowClient

mlflow.set_tracking_uri("sqlite:///mlflow.db")
client = MlflowClient()
exp = client.get_experiment_by_name("cancer_mama")
print("experiment:", exp.name if exp else "NOT FOUND")
if exp:
    runs = client.search_runs([exp.experiment_id])
    print("runs:", len(runs))
    for r in runs:
        print(r.info.run_name, r.info.status, r.data.params, r.data.metrics)
