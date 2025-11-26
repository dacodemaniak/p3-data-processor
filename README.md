# Data processor

Use this utility to process any structured file to obtain clean, normalize and ready data to use in a model.

## Principles

**Main advantages of COR pattern**

✅ Modularité
Chaque processor a une responsabilité unique

Interface standardisée (process(data, context))

Facile à tester unitairement

✅ Flexibility
- Simple steps organization
- Resilient processor update
- Chain dynamically configured

✅ Maintenability
- Isolated business logic
- Centralized logging
- Consistant error handling

✅ Extensibility
- Easiest new processor integration
- Reusable in other pipelines
- Different strategies supporting

    A[🚀 Pipeline starts] --> B[DataLoader]

    B --> C[DataAnonymizer]

    C --> D[StatisticalAnalyzer]

    D --> E[OutlierDetector]

    E --> F[DataCleanerProcessor]

    F --> G[DataNormalizer]

    G --> H[FinalAnalyzer]

    H --> I[DataSaver]

    I --> J[✅ Pipeline ends]

In this way, you're able to add some process easily.

### Detailed conception

**DataLoader**

Input: DataFrame

Output: Loaded dataFrame

Actions:

├── ✅ Load CSV file

├── ✅ Automatic backup

├── ✅ Basic format validation

└── ✅ Initial metrics stored in a Context

**DataAnonymizer**

Input: Raw dataframe

Output: Anonymized dataframe

Actions:

├── ✅ Column name scan (both french and english patterns)

├── ✅ Regex pattern detection

├── ✅ Anonymization strategy is applied (hash/delete/mask)

├── ✅ Log done transformations

└── ✅ Report anonymization in Context

**StatisticalAnalyzer**

Input: Anonymized dataframe

Output: Same dataframe + visualizations

Actions:

├── ✅ Descriptives statistics (mean, k-mean...)

├── ✅ Missing data analyzis

├── ✅ Visualizations:

│   ├── 📈 Distributions (histogrammes, Q-Q plots)

│   ├── 🔴 Dispersions (scatter plots)

│   ├── 🔥 Correlation Heatmaps

│   ├── 📦 Boxplots

│   └── 🔄 Multivariants pair plots

└── ✅ Store statistical reports

**OutlierDetector**

Input: Analyzed dataframe

Output: Same dataFrame + outliers detection

Actions:

├── ✅ IQR method (Interquartile Range)

├── ✅ Z-Score method

├── ✅ Isolation Forest (multivariant)

├── ✅ Normalisation test

├── ✅ skewness/kurtosis analysis

└── ✅ Full outlier report in the Context


**DataCleanerProcessor**

Input: DataFrame with detected outliers

Output: Cleaned DataFrame

Actions:

├── ✅ Missing data handling

│   ├── Column removing > 50% missing

│   ├── Numeric imputation (mean/median)

│   └── Categorial imputation (mode)

├── ✅ Outlier removing (according strategy)

├── ✅ Data integrity validation

└── ✅ Clean report in context

**DataNormalizer**

Input: Cleaned dataframe

Output: Normalized dataframe

Actions:

├── ✅ MinMax Normalization [0, 1]

├── ✅ Standardization (mean=0, std=1)

├── ✅ Keeps statistics relationships

└── ✅ Transformation reported in Context


**FinalAnalyzer**

Input: Normalized DataFrame

Output: Same dataFrame + quality metrics

Actions:

├── ✅ Final descriptive stats

├── ✅ Quality metrics setting:

│   ├── Data completion

│   ├── Global quality score

│   └── Final precision (≥ 0.8)

├── ✅ Post-processing visualizations

└── ✅ Business constraints validation

**DataSaver**

Input: Final dataframe

Output: New saved files

Actions:

├── ✅ CSV processed datas

├── ✅ Full JSON reporting:

│   ├── Pipeline configuration

│   ├── Steps results

│   ├── Evaluated statistics

│   ├── Quality metrics

│   └── Raised errors

├── ✅ Final metrics logging

└── ✅ Save validation

## How to run

`git clone https://github.com/dacodemaniak/p3-data-processor`
`cd p3-data_processor`
`pip install -e .`
`python -m data.main`

## Used modules

- "pandas>=2.0.0",
- "scikit-learn>=1.3.0",
- "matplotlib>=3.7.0",
- "seaborn>=0.12.0",
- "plotly>=5.15.0",
- "missingno>=0.5.0",
- "numpy>=1.24.0",
- "loguru",

## Default strategies used

```python
        'anonymization': {
            'strategy': 'hash',
            'explicit_sensitive_columns': []
        },
        'cleaning': {
            'missing_values_strategy': 'auto',
            'outlier_removal_method': 'iqr'
        },
        'normalization': {
            'method': 'minmax'
        }
```

Processing can be replayed using :

- anonymization.strategy : delete, hash or mask
- anonymization.explicit_sensitive_columns : some column headers you want to exclude without further analysis
- cleaning.missing_values_strategiy : auto, delete, impute
- cleaning.outlier_removal_method : iqr, zscore, isolation_forest
- normalization.method: minmax, maxabs

## Graphs

## 🖼️ Graph gallery (abstract)

| Distribution | Corrélations | Outliers |
|-------------|-------------|----------|
| ![Dist](screens/distribution_risque_personnel.png) | ![Corr](screens/correlation_heatmap.png) | ![Missing](screens/missing_values_bar.png) |
| *Distribution* | *Correlation* | *Missing datas* |

# Release notes

[2025-11-26]

- Add data_relevance_filter processor in chain : filter only non discriminant columns, anonymize identities
- Save intermediate file
- Add LOAN_PREDICTION.md file to document what columns must be kept or removed
- Save updates in log and report