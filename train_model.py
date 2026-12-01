
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score


# 1. LOAD DATASET
data = pd.read_csv("flights.csv")

print("Dataset loaded successfully!")

print("\nColumn Names:")
print(data.columns.tolist())


# 2. SELECT INPUT FEATURES
features = [
    "airline",
    "source",
    "destination",
    "month",
    "day",
    "departure_hour",
    "stops",
    "duration_min"
]

X = data[features]

# TARGET COLUMN
y = data["price"]


# 3. CATEGORICAL AND NUMERICAL COLUMNS
categorical_columns = [
    "airline",
    "source",
    "destination"
]

numerical_columns = [
    "month",
    "day",
    "departure_hour",
    "stops",
    "duration_min"
]


# 4. ENCODING
preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_columns
        )
    ],
    remainder="passthrough"
)


# 5. RANDOM FOREST MODEL
model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "regressor",
            RandomForestRegressor(
                n_estimators=200,
                random_state=42
            )
        )
    ]
)


# 6. SPLIT DATASET
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)


# 7. TRAIN MODEL
model.fit(X_train, y_train)

print("\nModel trained successfully!")


# 8. PREDICTION ON TEST DATA
predictions = model.predict(X_test)


# 9. MODEL EVALUATION
mae = mean_absolute_error(y_test, predictions)
r2 = r2_score(y_test, predictions)

print("\nMODEL EVALUATION")
print("-----------------------")
print("Mean Absolute Error:", round(mae, 2))
print("R2 Score:", round(r2, 2))


# 10. SAVE MODEL
joblib.dump(model, "flight_model.pkl")

print("\nModel saved as flight_model.pkl")
