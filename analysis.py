import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeRegressor

laptops = pd.read_csv("laptop_prices.csv")

print("\nBraki:")
print(laptops.isna().sum())

print("\nDuplikaty:", laptops.duplicated().sum())

laptops = laptops.drop_duplicates()

known_laptops = laptops[laptops["price_pln"].notna()].copy()
print(known_laptops.shape)

X = known_laptops[["age_years", "ram_gb", "storage_gb", "brand", "condition"]]
y = known_laptops["price_pln"]

print(X.shape)
print(y.shape)
print(X.isna().sum())

X_remaining, X_test, y_remaining, y_test = train_test_split(
    X, y, test_size=8, random_state=42
)

cv = KFold(n_splits=3, shuffle=True, random_state=42)

fold_scores = []

for round_number, (train_idx, val_idx) in enumerate(cv.split(X_remaining), start=1):
    print(
        "Runda:", round_number, "Trening:", len(train_idx), "Walidacja:", len(val_idx)
    )

    y_fold_train = y_remaining.iloc[train_idx]
    y_fold_val = y_remaining.iloc[val_idx]

    baseline_value = y_fold_train.mean()

    fold_mae = abs(baseline_value - y_fold_val).mean()
    fold_scores.append(fold_mae)

    print("Runda:", round_number, "MAE:", fold_mae, "zł")

print("\nMAE poszczególnych rund:", fold_scores)
print("Średnie MAE:", pd.Series(fold_scores).mean(), "zł")

numeric_columns = ["age_years", "ram_gb", "storage_gb"]
categorical_columns = ["brand", "condition"]

categorial_pipeline = Pipeline(
    [
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ]
)

preprocessing = ColumnTransformer(
    [
        ("numbers", SimpleImputer(strategy="mean"), numeric_columns),
        ("categories", categorial_pipeline, categorical_columns),
    ]
)

linear_pipeline = Pipeline(
    [("preprocessor", preprocessing), ("model", LinearRegression())]
)

scores = cross_val_score(
    linear_pipeline, X_remaining, y_remaining, cv=cv, scoring="neg_mean_absolute_error"
)
mae_scores = -scores

print("\nMAE poszczególnych rund:", mae_scores)
linear_mae = mae_scores.mean()
print("Średnie MAE modelu regresji liniowej:", linear_mae, "zł")

tree_2_pipeline = Pipeline(
    [
        ("preprocessing", preprocessing),
        ("model", DecisionTreeRegressor(max_depth=2, random_state=42)),
    ]
)

scores_tree_2 = cross_val_score(
    tree_2_pipeline, X_remaining, y_remaining, cv=cv, scoring="neg_mean_absolute_error"
)
mae_tree_2_scores = -scores_tree_2

print("\nMAE poszczególnych rund:", mae_tree_2_scores)
tree2_mae = mae_tree_2_scores.mean()
print("Średnie MAE drzewa o głębokości 2:", tree2_mae, "zł")

tree_5_pipeline = Pipeline(
    [
        ("preprocessing", preprocessing),
        ("model", DecisionTreeRegressor(max_depth=5, random_state=42)),
    ]
)

scores_tree_5 = cross_val_score(
    tree_5_pipeline, X_remaining, y_remaining, cv=cv, scoring="neg_mean_absolute_error"
)
mae_tree_5_scores = -scores_tree_5

print("\nMAE poszczególnych rund:", mae_tree_5_scores)
tree5_mae = mae_tree_5_scores.mean()
print("Średnie MAE drzewa o głębokości 5:", tree5_mae, "zł")

forest_pipeline = Pipeline(
    [
        ("preprocessing", preprocessing),
        (
            "model",
            RandomForestRegressor(n_estimators=100, max_depth=5, random_state=42),
        ),
    ]
)

forest_scores = cross_val_score(
    forest_pipeline, X_remaining, y_remaining, cv=cv, scoring="neg_mean_absolute_error"
)
mae_forest_scores = -forest_scores

print("\nMAE poszczególnych rund:", mae_forest_scores)
forest_mae = mae_forest_scores.mean()
print("Średnie MAE lasu:", forest_mae, "zł")

best_model = linear_pipeline

best_model.fit(X_remaining, y_remaining)
predictions = best_model.predict(X_test)

print("\nMAE względem y_test:", abs(predictions - y_test).mean(), "zł")

raport = X_test.copy()
raport["actual"] = y_test
raport["prediction"] = predictions
raport["absolute_error"] = abs(predictions - y_test)

biggest_mistakes = raport.sort_values("absolute_error", ascending=False)
print(biggest_mistakes.head(3))

raport.to_csv("analysis_raport.csv", index_label="source_row")

joblib.dump(best_model, "laptop_model.joblib")
