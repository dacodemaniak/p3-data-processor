# main.py
from src.data.infrastructure.pipeline_orchestrator import PipelineOrchestrator

if __name__ == "__main__":
    config = {
        'input_file': 'data_source/fichier-de-donnees-numeriques-69202f25dea8b267811864.csv',
        'output_file': 'data_source/processed_data.csv',
        'log_file': 'logs/pipeline.log',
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
    }
    
    orchestrator = PipelineOrchestrator(config)
    processed_data = orchestrator.run_pipeline(
        input_file=config['input_file'],
        output_file=config['output_file']
    )
    
    print("Pipeline execution completed!")
    print(f"Processed data shape: {processed_data.shape}")