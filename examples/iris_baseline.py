"""Reproducible teaching benchmark, not a claim of novel research."""
from pathlib import Path
import json
import sys
import sklearn
import numpy as np
from sklearn.datasets import load_iris
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
X,y=load_iris(return_X_y=True)
cv=StratifiedKFold(n_splits=5,shuffle=True,random_state=42)
models={"majority_baseline":DummyClassifier(strategy="most_frequent"),"logistic_regression":make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=42)),"knn_5":make_pipeline(StandardScaler(),KNeighborsClassifier(n_neighbors=5))}
result={"dataset":"sklearn.datasets.load_iris", "source":"https://archive.ics.uci.edu/dataset/53/iris", "samples":int(len(y)), "features":int(X.shape[1]),"classes":int(len(np.unique(y))),"python":sys.version.split()[0],"scikit_learn":sklearn.__version__,"numpy":np.__version__,"metric":"accuracy","protocol":"5-fold stratified CV, shuffle=True, random_state=42; no tuning; scaling fitted within train folds","models":{}}
for name,model in models.items():
    scores=cross_val_score(model,X,y,scoring='accuracy',cv=cv,error_score='raise')
    result['models'][name]={"fold_accuracy":[round(float(s),6) for s in scores],"mean_accuracy":round(float(scores.mean()),6),"fold_sd":round(float(scores.std(ddof=1)),6)}
path=Path(__file__).with_name('iris_results.json')
path.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
