from loguru import logger
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import missingno as msno
from scipy import stats
from pathlib import Path
from typing import Dict

class Statistizer:
    """Handles statistical analysis and data visualization"""
    
    def __init__(self):
        self.stats_report = {}
        self.visualization_path = "visualizations"
        Path(self.visualization_path).mkdir(exist_ok=True)
    
    def generate_descriptive_stats(self, df: pd.DataFrame) -> Dict:
        """Generate comprehensive descriptive statistics"""
        logger.info("Generating descriptive statistics...")
        stats = {}
        
        # Basic info
        stats['shape'] = df.shape
        stats['columns'] = list(df.columns)
        stats['dtypes'] = df.dtypes.astype(str).to_dict()
        
        logger.debug(f"Dataset shape: {df.shape}")
        logger.debug(f"Data types: {df.dtypes.to_dict()}")
        
        # Descriptive statistics for numerical columns
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        if len(numerical_cols) > 0:
            stats['numerical_stats'] = df[numerical_cols].describe().to_dict()
            stats['variance'] = df[numerical_cols].var().to_dict()
            stats['skewness'] = df[numerical_cols].skew().to_dict()
            stats['kurtosis'] = df[numerical_cols].kurtosis().to_dict()
            
            logger.info(f"Numerical columns analyzed: {list(numerical_cols)}")
            for col in numerical_cols:
                logger.debug(f"  {col}: mean={df[col].mean():.2f}, std={df[col].std():.2f}")
        
        # Descriptive statistics for categorical columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            stats['categorical_stats'] = {}
            for col in categorical_cols:
                stats['categorical_stats'][col] = {
                    'unique_count': df[col].nunique(),
                    'most_frequent': df[col].mode().iloc[0] if not df[col].mode().empty else None,
                    'frequency': df[col].value_counts().to_dict()
                }
            logger.info(f"Categorical columns analyzed: {list(categorical_cols)}")
        
        self.stats_report['descriptive_stats'] = stats
        logger.success("Descriptive statistics generated successfully")
        
        return stats
    
    def analyze_missing_values(self, df: pd.DataFrame) -> Dict:
        """Analyze missing values pattern"""
        logger.info("Analyzing missing values...")
        missing_analysis = {}
        
        total_cells = df.size
        missing_cells = df.isnull().sum().sum()
        missing_analysis['overall_missing_percentage'] = (missing_cells / total_cells) * 100
        
        # Missing values by column
        missing_by_column = df.isnull().sum()
        missing_analysis['missing_by_column'] = missing_by_column[missing_by_column > 0].to_dict()
        missing_analysis['missing_percentage_by_column'] = (df.isnull().sum() / len(df) * 100).to_dict()
        
        # Missing values pattern
        missing_analysis['missing_pattern'] = {
            'complete_columns': missing_by_column[missing_by_column == 0].index.tolist(),
            'incomplete_columns': missing_by_column[missing_by_column > 0].index.tolist()
        }
        
        # Log missing values information
        if missing_cells > 0:
            logger.warning(f"Missing values detected: {missing_cells} cells ({missing_analysis['overall_missing_percentage']:.2f}%)")
            for col, count in missing_analysis['missing_by_column'].items():
                percentage = missing_analysis['missing_percentage_by_column'][col]
                logger.warning(f"  {col}: {count} missing values ({percentage:.2f}%)")
        else:
            logger.success("No missing values detected")
        
        self.stats_report['missing_analysis'] = missing_analysis
        return missing_analysis
    
    def create_visualizations(self, df: pd.DataFrame):
        """Create comprehensive visualizations"""
        logger.info("Creating visualizations...")
        try:
            self._create_missing_values_plot(df)
            self._create_distribution_plots(df)
            self._create_correlation_heatmap(df)
            self._create_boxplots(df)
            logger.success("All visualizations created successfully")
        except Exception as e:
            logger.error(f"Error creating visualizations: {str(e)}")
    
    def _create_missing_values_plot(self, df: pd.DataFrame):
        """Create missing values visualization"""
        try:
            plt.figure(figsize=(12, 8))
            msno.matrix(df)
            plt.title('Missing Values Matrix')
            plt.savefig(f'{self.visualization_path}/missing_values_matrix.png', 
                       bbox_inches='tight', dpi=300)
            plt.close()
            logger.debug("Missing values matrix plot created")
            
            # Bar plot of missing values
            missing_percent = (df.isnull().sum() / len(df)) * 100
            missing_percent = missing_percent[missing_percent > 0]
            
            if len(missing_percent) > 0:
                plt.figure(figsize=(10, 6))
                missing_percent.sort_values(ascending=False).plot(kind='bar')
                plt.title('Percentage of Missing Values by Column')
                plt.ylabel('Percentage (%)')
                plt.xticks(rotation=45)
                plt.tight_layout()
                plt.savefig(f'{self.visualization_path}/missing_values_bar.png', 
                           bbox_inches='tight', dpi=300)
                plt.close()
                logger.debug("Missing values bar plot created")
                
        except Exception as e:
            logger.warning(f"Could not create missing values plot: {str(e)}")
    
    def _create_distribution_plots(self, df: pd.DataFrame):
        """Create distribution plots for numerical columns"""
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numerical_cols:
            try:
                fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
                
                # Histogram
                ax1.hist(df[col].dropna(), bins=30, alpha=0.7, edgecolor='black')
                ax1.set_title(f'Distribution of {col}')
                ax1.set_xlabel(col)
                ax1.set_ylabel('Frequency')
                
                # Q-Q plot
                stats.probplot(df[col].dropna(), dist="norm", plot=ax2)
                ax2.set_title(f'Q-Q Plot of {col}')
                
                plt.tight_layout()
                plt.savefig(f'{self.visualization_path}/distribution_{col}.png', 
                           bbox_inches='tight', dpi=300)
                plt.close()
                logger.debug(f"Distribution plot created for {col}")
                
            except Exception as e:
                logger.warning(f"Could not create distribution plot for {col}: {str(e)}")
    
    def _create_correlation_heatmap(self, df: pd.DataFrame):
        """Create correlation heatmap for numerical columns"""
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        
        if len(numerical_cols) > 1:
            try:
                plt.figure(figsize=(10, 8))
                correlation_matrix = df[numerical_cols].corr()
                sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', 
                           center=0, fmt='.2f', linewidths=0.5)
                plt.title('Correlation Heatmap')
                plt.tight_layout()
                plt.savefig(f'{self.visualization_path}/correlation_heatmap.png', 
                           bbox_inches='tight', dpi=300)
                plt.close()
                logger.debug("Correlation heatmap created")
            except Exception as e:
                logger.warning(f"Could not create correlation heatmap: {str(e)}")
    
    def _create_boxplots(self, df: pd.DataFrame):
        """Create boxplots for numerical columns"""
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        
        if len(numerical_cols) > 0:
            try:
                n_cols = min(3, len(numerical_cols))
                n_rows = (len(numerical_cols) + n_cols - 1) // n_cols
                
                fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 5*n_rows))
                if n_rows == 1:
                    axes = [axes] if n_cols == 1 else axes
                else:
                    axes = axes.flatten()
                
                for i, col in enumerate(numerical_cols):
                    if i < len(axes):
                        df.boxplot(column=col, ax=axes[i])
                        axes[i].set_title(f'Boxplot of {col}')
                
                # Remove empty subplots
                for i in range(len(numerical_cols), len(axes)):
                    fig.delaxes(axes[i])
                
                plt.tight_layout()
                plt.savefig(f'{self.visualization_path}/boxplots.png', 
                           bbox_inches='tight', dpi=300)
                plt.close()
                logger.debug("Boxplots created")
            except Exception as e:
                logger.warning(f"Could not create boxplots: {str(e)}")