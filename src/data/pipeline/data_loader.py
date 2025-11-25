import pandas as pd
from ..core.processor_chain import DataProcessor
from ..core.file_manager import FileManager
from loguru import logger

class DataLoader(DataProcessor):
    """Load data from source file"""
    
    def __init__(self):
        super().__init__()
        self.file_manager = FileManager()
    
    def _process(self, data: pd.DataFrame, context) -> pd.DataFrame:
        # If data is already loaded (for testing), return it
        if data is not None and not data.empty:
            logger.info("Using pre-loaded data")
            return data
        
        # Load data from file
        logger.info(f"Loading data from: {context.input_file}")
        loaded_data = self.file_manager.load_data(context.input_file)
        
        # Store initial metrics
        context.add_statistic('initial_shape', loaded_data.shape)
        context.add_statistic('initial_columns', list(loaded_data.columns))
        
        return loaded_data