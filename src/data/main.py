# main.py
from src.data.infrastructure.pipeline_orchestrator import PipelineOrchestrator

if __name__ == "__main__":
    config = {
        'input_file': 'data_source/fichier-de-donnees-mixtes-6920344a2a6cd267411281.csv',
        'output_file': 'data_source/processed_data.csv',
        'log_file': 'logs/pipeline.log',
        'anonymization': {
            'strategy': 'hash',
            'explicit_sensitive_columns': ['nom', 'prenom']
        },
        'cleaning': {
            'missing_values_strategy': 'auto',
            'outlier_removal_method': 'iqr'
        },
        'relevance_filter': {
            'strict_mode': True,
            'allowed_columns': [
                'nom',
                'prenom',
                'revenu_estime_mois',
                'loyer_mensuel',
                'montant_pret'
            ]
        },
        'normalization': {
            'method': 'minmax'
        }
    }
    
    orchestrator = PipelineOrchestrator(config)

    print("🚀 Starting compliant data processing pipeline...")
    print("📏 STRICT mode: Only 5 essential columns will be preserved")

    processed_data = orchestrator.run_pipeline(
        input_file=config['input_file'],
        output_file=config['output_file']
    )
    
    print("Pipeline execution completed!")
    print(f"Processed data shape: {processed_data.shape}")

    print(f"🎯 Final columns: {list(processed_data.columns)}")

    # Final checks
    expected_columns = {
        'nom',
        'prenom',
        'revenu_estime_mois',
        'loyer_mensuel',
        'montant_pret'
    }
    actual_columns = set(processed_data.columns)

    if set(expected_columns) == set(actual_columns):
        print("✅ Data minimization successful: Only essential columns are present.")
    else:
        print("❌ Data minimization failed: Unexpected columns found.")
        print(f"   Expected: {expected_columns}")
        print(f"   Actual: {actual_columns}")