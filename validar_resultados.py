"""
validar_resultados.py - Reproduz a etapa de classificacao (Experimento 6)
a partir das matrizes de caracteristicas ja salvas em results/features/.

Permite conferir as metricas do pipeline sem baixar o dataset LC25000 e sem
reprocessar as 500 imagens (o pipeline completo leva cerca de 30 minutos).

Uso:
    python validar_resultados.py
"""

import os

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC

import config


def carregar_features():
    base = config.FEATURES_DIR
    X_sel = np.load(os.path.join(base, "exp5_selected_features.npy"))
    X_all = np.load(os.path.join(base, "exp5_X_normalized.npy"))
    labels = np.load(os.path.join(base, "exp4_all_labels.npy"))
    with open(os.path.join(base, "exp5_selected_names.txt"), encoding="utf-8") as f:
        nomes = [linha.strip() for linha in f if linha.strip()]
    classes = sorted(np.unique(labels))
    y = np.array([classes.index(lbl) for lbl in labels])
    return X_sel, X_all, y, nomes, classes


def main():
    X_sel, X_all, y, nomes, classes = carregar_features()
    print(f"Amostras: {len(y)} | classes: {classes} | contagem: {np.bincount(y).tolist()}")
    print(f"Features selecionadas pelo RELIEF ({X_sel.shape[1]}): {', '.join(nomes)}")

    X_train, X_test, y_train, y_test = train_test_split(
        X_sel, y, test_size=config.TEST_SIZE,
        random_state=config.RANDOM_STATE, stratify=y,
    )
    cv = StratifiedKFold(n_splits=config.CV_FOLDS, shuffle=True,
                         random_state=config.RANDOM_STATE)

    classificadores = {
        "SVM (RBF)": SVC(kernel="rbf", C=config.SVM_C, gamma=config.SVM_GAMMA,
                         random_state=config.RANDOM_STATE),
        "Random Forest": RandomForestClassifier(
            n_estimators=config.RANDOM_FOREST_N_ESTIMATORS,
            random_state=config.RANDOM_STATE),
        "KNN (k=5)": KNeighborsClassifier(n_neighbors=config.KNN_N_NEIGHBORS),
    }

    print(f"\nTreino/teste: {len(y_train)}/{len(y_test)} (estratificado, seed={config.RANDOM_STATE})")
    print(f"{'Classificador':<16}{'Acc teste':>10}{'AUC teste':>11}{'CV 5-fold':>18}")
    for nome, clf in classificadores.items():
        clf.fit(X_train, y_train)
        acc = accuracy_score(y_test, clf.predict(X_test))
        if hasattr(clf, "decision_function"):
            pontuacao = clf.decision_function(X_test)
        else:
            pontuacao = clf.predict_proba(X_test)[:, 1]
        auc = roc_auc_score(y_test, pontuacao)
        scores = cross_val_score(clf, X_sel, y, cv=cv, scoring="accuracy")
        print(f"{nome:<16}{acc:>10.4f}{auc:>11.4f}{scores.mean():>11.4f} +/- {scores.std():.4f}")

    print("\nImpacto da selecao de caracteristicas (SVM RBF, CV 5-fold):")
    for rotulo, X in [("Todas", X_all), ("Selecionadas", X_sel)]:
        svm = SVC(kernel="rbf", C=config.SVM_C, gamma=config.SVM_GAMMA,
                  random_state=config.RANDOM_STATE)
        scores = cross_val_score(svm, X, y, cv=cv, scoring="accuracy")
        print(f"  {rotulo:<13}({X.shape[1]:>2} features): {scores.mean():.4f} +/- {scores.std():.4f}")


if __name__ == "__main__":
    main()
