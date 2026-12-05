# FinSight Architecture

```mermaid
flowchart TD
A[CSV Datasets] --> B[Data Validation]
B --> C[Data Cleaning]
C --> D[Feature Engineering]
D --> E[PostgreSQL - 7 Tables]
E --> F[SQL Analytics]
F --> G[Statistical Analysis]
F --> H[Risk Analytics]
D --> I[ML Pipeline]
I --> J[Model Evaluation]
G --> K[Interactive Dashboard]
H --> K
J --> K
K --> L[Reports and Visualizations]
```
