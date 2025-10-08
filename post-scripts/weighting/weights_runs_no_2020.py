#!/usr/bin/env python3

import sys
import os
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from typing import Dict, List, Tuple, Any
from scipy import stats

class ImprovedCalibrationMetrics:
    """Enhanced calibration metrics specifically designed for epidemiological models."""
    
    def __init__(self):
        self.demographic_weights = {
            'males': 1.0,
            'females': 1.0, 
            'blacks': 1.0,    # Higher weight - often higher rates, important for health equity
            'hispanics': 1.0,
            'whites': 1.0
        }
    
    def corrected_r_squared(self, simulated: List[float], observed: List[float]) -> float:
        """Corrected R-squared calculation using proper formula."""
        simulated = np.array(simulated)
        observed = np.array(observed)
        
        if len(simulated) != len(observed) or len(observed) == 0:
            return np.nan
            
        ss_res = np.sum((observed - simulated) ** 2)
        ss_tot = np.sum((observed - np.mean(observed)) ** 2)
        
        if ss_tot == 0:
            return 0.0 if ss_res == 0 else -np.inf
            
        return 1.0 - (ss_res / ss_tot)
    
    def normalized_rmse(self, simulated: List[float], observed: List[float]) -> float:
        """Root Mean Square Error normalized by the mean of observed values."""
        simulated = np.array(simulated)
        observed = np.array(observed)
        
        if len(observed) == 0 or np.mean(observed) == 0:
            return np.inf
            
        rmse = np.sqrt(np.mean((observed - simulated) ** 2))
        return rmse / np.mean(observed)
    
    def mean_absolute_percentage_error(self, simulated: List[float], observed: List[float]) -> float:
        """Mean Absolute Percentage Error - scale-independent metric."""
        simulated = np.array(simulated)
        observed = np.array(observed)
        
        mask = observed != 0
        if not np.any(mask):
            return np.inf
            
        return np.mean(np.abs((observed[mask] - simulated[mask]) / observed[mask])) * 100
    
    def relative_bias(self, simulated: List[float], observed: List[float]) -> float:
        """Relative bias to detect systematic over/under-prediction."""
        simulated = np.array(simulated)
        observed = np.array(observed)
        
        if np.mean(observed) == 0:
            return np.inf
            
        return (np.mean(simulated) - np.mean(observed)) / np.mean(observed) * 100
    
    def nash_sutcliffe_efficiency(self, simulated: List[float], observed: List[float]) -> float:
        """Nash-Sutcliffe Efficiency - popular in environmental modeling."""
        simulated = np.array(simulated)
        observed = np.array(observed)
        
        ss_res = np.sum((observed - simulated) ** 2)
        ss_tot = np.sum((observed - np.mean(observed)) ** 2)
        
        if ss_tot == 0:
            return 0.0 if ss_res == 0 else -np.inf
            
        return 1.0 - (ss_res / ss_tot)
    
    def concordance_correlation_coefficient(self, simulated: List[float], observed: List[float]) -> float:
        """Lin's Concordance Correlation Coefficient - measures agreement rather than just correlation."""
        simulated = np.array(simulated)
        observed = np.array(observed)
        
        if len(simulated) < 2:
            return np.nan
            
        # Pearson correlation coefficient
        try:
            corr_coef = np.corrcoef(simulated, observed)[0, 1]
            if np.isnan(corr_coef):
                return np.nan
        except:
            return np.nan
        
        # Means and variances
        mean_sim = np.mean(simulated)
        mean_obs = np.mean(observed)
        var_sim = np.var(simulated, ddof=1)
        var_obs = np.var(observed, ddof=1)
        
        # Concordance correlation coefficient
        numerator = 2 * corr_coef * np.sqrt(var_sim * var_obs)
        denominator = var_sim + var_obs + (mean_sim - mean_obs) ** 2
        
        if denominator == 0:
            return 0.0
            
        return numerator / denominator
    
    def mean_gap(self, simulated, observed) -> float:
        simulated = np.array(simulated); observed = np.array(observed)
        if len(simulated) != len(observed) or len(observed) == 0:
            return np.nan
        return float(np.mean(simulated) - np.mean(observed))

    def calculate_all_metrics(self, simulated: List[float], observed: List[float]) -> Dict[str, float]:
        metrics = {
            'R²_corrected': self.corrected_r_squared(simulated, observed),
            'NRMSE': self.normalized_rmse(simulated, observed),
            'MAPE': self.mean_absolute_percentage_error(simulated, observed),
            'Relative_Bias': self.relative_bias(simulated, observed),
            'NSE': self.nash_sutcliffe_efficiency(simulated, observed),
            'CCC': self.concordance_correlation_coefficient(simulated, observed),
        }
        gap = self.mean_gap(simulated, observed)
        metrics['Mean_Gap'] = gap
        metrics['Abs_Mean_Gap'] = abs(gap)
        return metrics
    
    def composite_score(self, metrics: Dict[str, float]) -> float:
        """Calculate weighted composite calibration score."""
        # Convert metrics to 0-1 scale (higher is better)
        r2_score = max(0, metrics['R²_corrected'])
        nse_score = max(0, metrics['NSE'])
        ccc_score = max(0, metrics['CCC']) if not np.isnan(metrics['CCC']) else 0
        
        # Convert error metrics (lower is better) to scores (higher is better)
        mape_score = max(0, 1 - min(metrics['MAPE'], 100) / 100) if not np.isinf(metrics['MAPE']) else 0
        nrmse_score = max(0, 1 - min(metrics['NRMSE'], 2)) if not np.isinf(metrics['NRMSE']) else 0
        bias_penalty = max(0, 1 - abs(metrics['Relative_Bias']) / 50) if not np.isinf(metrics['Relative_Bias']) else 0
        
        # Weighted average
        composite = (r2_score * 0.25 + nse_score * 0.20 + ccc_score * 0.20 + 
                    mape_score * 0.15 + nrmse_score * 0.15 + bias_penalty * 0.05)
        
        return composite


class HIVDataAnalyzer:
    """Analyzes HIV epidemiological data from simulation results."""
    
    def __init__(self, year: int, month: int, path_to_batch: str, generic_filename: str):
        self.arg_year = year
        self.arg_month = month
        self.arg_path_to_batch = path_to_batch
        self.generic_filename = generic_filename
        
        # Years to analyze - split into calibration years (with targets) and projection years
        self.calibration_years = list(range(2014, 2024))  # Years with target data
        self.projection_years = list(range(2024, 2033))   # Projection years (2024-2032)
        self.analysis_years = self.calibration_years + self.projection_years
        
        # Demographics configuration
        self.demographics = {
            'males': {'index': 1, 'color': 'blue'},
            'females': {'index': 2, 'color': 'coral'},
            'blacks': {'index': 3, 'color': 'green'},
            'hispanics': {'index': 4, 'color': 'purple'},
            'whites': {'index': 5, 'color': 'orange'}
        }
        
        # Target HIV rates per 100K for Miami-Dade
        self.target_rates = {
            2014: [74.4, 13.9, 88.1, 35.8, 30.2],  # [Male, Female, Black, Hispanic, White]
            2015: [80.7, 18.2, 92.6, 42.4, 30.0],
            2016: [75.1, 16.3, 83.5, 40.0, 27.7],
            2017: [64.7, 15.4, 79.8, 33.7, 23.9],
            2018: [65.5, 13.2, 76.4, 31.8, 32.1],
            2019: [62.5, 13.4, 68.3, 33.5, 24.4],
            2020: [0.5*(62.5+52.0), 0.5*(13.4+9.9), 0.5*(68.3+62.5), 0.5*(33.5+26.4), 0.5*(24.4+18.4)],
            2021: [52.0, 9.9, 62.5, 26.4, 15.5],
            2022: [62.9, 11.1, 68.6, 34.2, 17.0],
            2023: [63.5, 12.6, 88.8, 31.9, 16.6]
        }
        
        # Initialize improved metrics calculator
        self.metrics_calculator = ImprovedCalibrationMetrics()
        
        # Data containers
        self.population_data = {year: [] for year in self.analysis_years}
        self.diagnosis_data = {year: [] for year in self.analysis_years}
        self.hiv_rates = {year: [] for year in self.analysis_years}
        self.demographic_rates = {demo: [] for demo in self.demographics.keys()}
        self.calibration_metrics = {}  # Store detailed metrics for each run
        
        # File handles for output
        self.output_files = {}

    def extract_run_id(self, filename: str, suffix: str) -> int:
        """Extract run ID from filename."""
        base_name = filename.split('_')[-1].replace('.xls', '')
        run_id_str = base_name.replace(suffix, '').replace(self.generic_filename, '')
        return int(run_id_str)

    def load_passed_ids(self) -> List[int]:
        """Load list of passed run IDs."""
        try:
            passed_ids_df = pd.read_csv("PassedIDs_list.csv")
            return passed_ids_df["passed_id"].tolist()
        except FileNotFoundError:
            print("Warning: PassedIDs_list.csv not found. Processing all files.")
            return []

    def open_output_files(self):
        """Open all output files for writing."""
        file_types = ['pop', 'diag', 'rate']
        
        for file_type in file_types:
            for year in self.analysis_years:
                filename = f"HIV_{file_type}_{year}.txt"
                self.output_files[f"{file_type}_{year}"] = open(filename, 'w')
        
        # Demographic-specific files
        for demo in self.demographics.keys():
            filename = f"HIV_rate_{demo}.txt"
            self.output_files[f"rate_{demo}"] = open(filename, 'w')
        
        # Enhanced calibration metrics files
        self.output_files['weights'] = open("HIV_rate_all_weights.txt", 'w')
        self.output_files['detailed_metrics'] = open("HIV_calibration_metrics_detailed.txt", 'w')
        self.output_files['summary_metrics'] = open("HIV_calibration_metrics_summary.txt", 'w')
        
        # Detailed metrics header
        header = ("run_id\tdemographic\tR2_corrected\tNRMSE\tMAPE\tRelative_Bias\tNSE\tCCC\t"
                "Mean_Gap\tAbs_Mean_Gap\tComposite_Score\tWeight\n")
        self.output_files['detailed_metrics'].write(header)

        # Summary header
        summary_header = ("run_id\toverall_composite\tweighted_composite\tbest_demo\tworst_demo\t"
                        "avg_R2\tavg_NSE\tavg_CCC\tavg_bias\tavg_abs_gap\tweighted_abs_gap\n")
        self.output_files['summary_metrics'].write(summary_header)

    def close_output_files(self):
        """Close all output files."""
        for file_handle in self.output_files.values():
            file_handle.close()

    def process_population_file(self, filepath: str, run_id: int):
        """Process a population data file."""
        print(f'Extracting data from Population file: {filepath}')
        
        df = pd.read_csv(filepath, delimiter='\t', skiprows=2)
        
        # Extract demographic columns
        pop_data = {
            'male': df.iloc[:, 12],
            'female': df.iloc[:, 11], 
            'black': df.iloc[:, 16],
            'hispanic': df.iloc[:, 19],
            'white': df.iloc[:, 18]
        }
        
        # Calculate data for each year
        num_years = int((len(df) - self.arg_month) / 12)
        
        for i in range(num_years):
            year = self.arg_year + i + 1
            if year in self.analysis_years:
                december_idx = self.arg_month + (i + 1) * 12 - 1
                
                year_data = [
                    run_id,
                    int(pop_data['male'].iloc[december_idx]),
                    int(pop_data['female'].iloc[december_idx]),
                    int(pop_data['black'].iloc[december_idx]),
                    int(pop_data['hispanic'].iloc[december_idx]),
                    int(pop_data['white'].iloc[december_idx])
                ]
                
                self.population_data[year].append(year_data)
                
                # Write to file
                file_key = f"pop_{year}"
                if file_key in self.output_files:
                    self.output_files[file_key].write('\t'.join(map(str, year_data)) + '\n')

    def process_art_file(self, filepath: str, run_id: int):
        """Process an ART rollout data file."""
        print(f'Extracting data from ARTRollout file: {filepath}')
        
        df = pd.read_csv(filepath, delimiter='\t', skiprows=3)
        
        # Extract new diagnosis columns
        diag_data = {
            'male': df.iloc[:, 50],
            'female': df.iloc[:, 51],
            'black': df.iloc[:, 55],
            'hispanic': df.iloc[:, 58],
            'white': df.iloc[:, 57]
        }
        
        # Calculate annual sums
        num_years = int((len(df) - self.arg_month) / 12)
        
        for i in range(num_years):
            year = self.arg_year + i + 1
            if year in self.analysis_years:
                start_idx = self.arg_month + i * 12 - 1
                end_idx = self.arg_month + (i + 1) * 12 - 1
                
                year_data = [
                    run_id,
                    int(diag_data['male'].iloc[start_idx:end_idx].astype(int).sum()),
                    int(diag_data['female'].iloc[start_idx:end_idx].astype(int).sum()),
                    int(diag_data['black'].iloc[start_idx:end_idx].astype(int).sum()),
                    int(diag_data['hispanic'].iloc[start_idx:end_idx].astype(int).sum()),
                    int(diag_data['white'].iloc[start_idx:end_idx].astype(int).sum())
                ]
                
                self.diagnosis_data[year].append(year_data)
                
                # Write to file
                file_key = f"diag_{year}"
                if file_key in self.output_files:
                    self.output_files[file_key].write('\t'.join(map(str, year_data)) + '\n')

    def calculate_hiv_rates(self):
        """Calculate HIV rates per 100,000 population."""
        for year in self.analysis_years:
            for diag_entry in self.diagnosis_data[year]:
                for pop_entry in self.population_data[year]:
                    if diag_entry[0] == pop_entry[0]:  # Same run ID
                        run_id = diag_entry[0]
                        rates = [run_id]
                        
                        # Calculate rates for each demographic (skip run_id at index 0)
                        for i in range(1, 6):
                            if pop_entry[i] > 0:
                                rate = (diag_entry[i] / pop_entry[i]) * 100000
                            else:
                                rate = 0.0
                            rates.append(rate)
                        
                        self.hiv_rates[year].append(rates)
                        
                        # Write to file
                        file_key = f"rate_{year}"
                        if file_key in self.output_files:
                            self.output_files[file_key].write('\t'.join(map(str, rates)) + '\n')

    def calculate_demographic_rates_and_r_squared(self):
        """Calculate demographic rates and comprehensive calibration metrics."""
        # Get unique run IDs
        if not self.hiv_rates[self.calibration_years[0]]:
            return
            
        run_ids = [entry[0] for entry in self.hiv_rates[self.calibration_years[0]]]
        
        for i, run_id in enumerate(run_ids):
            # Verify run ID consistency across calibration years
            if not all(self.hiv_rates[year][i][0] == run_id for year in self.calibration_years 
                      if i < len(self.hiv_rates[year])):
                continue
            
            # Store metrics for this run
            self.calibration_metrics[run_id] = {}
                
            for demo_name, demo_config in self.demographics.items():
                index = demo_config['index']
                
                # Get observed targets for this demographic (calibration years only)
                observed = [self.target_rates[year][index - 1] for year in self.calibration_years]
                
                # Get simulated values for this demographic (calibration years only)
                simulated_calibration = [self.hiv_rates[year][i][index] for year in self.calibration_years 
                                       if i < len(self.hiv_rates[year])]
                
                # Get simulated values for projection years
                simulated_projection = []
                for year in self.projection_years:
                    if i < len(self.hiv_rates[year]):
                        simulated_projection.append(self.hiv_rates[year][i][index])
                    else:
                        simulated_projection.append(0.0)  # Default if no data
                
                # Combine calibration and projection data
                all_simulated = simulated_calibration + simulated_projection
                
                # Calculate comprehensive metrics using calibration data
                if len(simulated_calibration) == len(observed):
                    metrics = self.metrics_calculator.calculate_all_metrics(simulated_calibration, observed)
                    composite_score = self.metrics_calculator.composite_score(metrics)
                    weight = self.metrics_calculator.demographic_weights.get(demo_name, 1.0)
                    
                    # Store metrics for this run and demographic
                    self.calibration_metrics[run_id][demo_name] = {
                        'metrics': metrics,
                        'composite_score': composite_score,
                        'weight': weight
                    }
                    
                    # Write detailed metrics
                    metrics_row = f"{run_id}\t{demo_name}"
                    for metric_name, value in metrics.items():
                        metrics_row += f"\t{value:.6f}" if not (np.isnan(value) or np.isinf(value)) else f"\tNA"
                    metrics_row += f"\t{composite_score:.6f}\t{weight:.1f}\n"
                    self.output_files['detailed_metrics'].write(metrics_row)
                    
                    # Use corrected R-squared for backward compatibility
                    r_squared = metrics['R²_corrected']
                else:
                    r_squared = 0.0
                    composite_score = 0.0
                
                # Store demographic data (all years + R-squared for compatibility)
                demo_data = [run_id] + all_simulated + [r_squared]
                self.demographic_rates[demo_name].append(demo_data)
                
                # Write to demographic file
                file_key = f"rate_{demo_name}"
                if file_key in self.output_files:
                    self.output_files[file_key].write('\t'.join(map(str, demo_data)) + '\n')

    def calculate_r_squared(self, simulated: List[float], observed: List[float]) -> float:
        """Calculate R-squared value using corrected formula."""
        return self.metrics_calculator.corrected_r_squared(simulated, observed)

    def calculate_aggregate_weights(self):
        if not self.demographic_rates['males']:
            return
            
        num_runs = len(self.demographic_rates['males'])
        for i in range(num_runs):
            run_id = self.demographic_rates['males'][i][0]

            # reset per-run accumulators
            all_abs_gap = []
            weighted_abs_gap_terms = []
            
            # Verify run ID consistency across demographics
            if not all(self.demographic_rates[demo][i][0] == run_id for demo in self.demographics.keys()):
                continue
            
            if run_id not in self.calibration_metrics:
                continue
            
            # Collect metrics across all demographics
            all_composite_scores = []
            weighted_composite_scores = []
            all_r2 = []
            all_nse = []
            all_ccc = []
            all_bias = []
            demo_performance = {}
            
            for demo_name in self.demographics.keys():
                if demo_name in self.calibration_metrics[run_id]:
                    metrics = self.calibration_metrics[run_id][demo_name]['metrics']
                    composite = self.calibration_metrics[run_id][demo_name]['composite_score']
                    weight = self.calibration_metrics[run_id][demo_name]['weight']
                    
                    all_composite_scores.append(composite)
                    weighted_composite_scores.append(composite * weight)
                    demo_performance[demo_name] = composite
                    
                    if not (np.isnan(metrics.get('Abs_Mean_Gap', np.nan)) or np.isinf(metrics.get('Abs_Mean_Gap', np.nan))):
                        all_abs_gap.append(metrics['Abs_Mean_Gap'])
                        weighted_abs_gap_terms.append(metrics['Abs_Mean_Gap'] * weight)                  
                    if not (np.isnan(metrics['R²_corrected']) or np.isinf(metrics['R²_corrected'])):
                        all_r2.append(metrics['R²_corrected'])
                    if not (np.isnan(metrics['NSE']) or np.isinf(metrics['NSE'])):
                        all_nse.append(metrics['NSE'])
                    if not (np.isnan(metrics['CCC']) or np.isinf(metrics['CCC'])):
                        all_ccc.append(metrics['CCC'])
                    if not (np.isnan(metrics['Relative_Bias']) or np.isinf(metrics['Relative_Bias'])):
                        all_bias.append(metrics['Relative_Bias'])
            
            # Calculate overall scores
            overall_composite = np.mean(all_composite_scores) if all_composite_scores else 0.0         
            total_weight = sum(self.metrics_calculator.demographic_weights[demo] for demo in self.demographics.keys())
            weighted_composite = sum(weighted_composite_scores) / total_weight if weighted_composite_scores else 0.0
            
            avg_abs_gap = np.mean(all_abs_gap) if all_abs_gap else 0.0
            weighted_abs_gap = (sum(weighted_abs_gap_terms) / total_weight) if weighted_abs_gap_terms else 0.0

            
            # Find best and worst performing demographics
            best_demo = max(demo_performance, key=demo_performance.get) if demo_performance else "none"
            worst_demo = min(demo_performance, key=demo_performance.get) if demo_performance else "none"
            
            # Calculate averages
            avg_r2 = np.mean(all_r2) if all_r2 else 0.0
            avg_nse = np.mean(all_nse) if all_nse else 0.0
            avg_ccc = np.mean(all_ccc) if all_ccc else 0.0
            avg_bias = np.mean(np.abs(all_bias)) if all_bias else 0.0
            
            # Write to weights file (maintain backward compatibility)
            if 'weights' in self.output_files:
                traditional_r2_avg = np.mean([self.demographic_rates[demo][i][-1] for demo in self.demographics.keys()])
                self.output_files['weights'].write(
                    f"{run_id}\t{traditional_r2_avg:.6f}\t{weighted_composite:.6f}\t{weighted_abs_gap:.6f}\n"
                )

            # summary file (add avg_abs_gap & weighted_abs_gap at end)
            if 'summary_metrics' in self.output_files:
                summary_row = (
                    f"{run_id}\t{overall_composite:.6f}\t{weighted_composite:.6f}\t"
                    f"{best_demo}\t{worst_demo}\t{avg_r2:.6f}\t{avg_nse:.6f}\t"
                    f"{avg_ccc:.6f}\t{avg_bias:.6f}\t{avg_abs_gap:.6f}\t{weighted_abs_gap:.6f}\n"
                )
                self.output_files['summary_metrics'].write(summary_row)

    def create_plots(self):
        """Create plots for each demographic."""
        for demo_name, demo_config in self.demographics.items():
            if not self.demographic_rates[demo_name]:
                continue
                
            plt.figure(figsize=(12, 8))
            plt.xlabel('Year')
            plt.ylabel('HIV+ Rate (per 100K)')
            plt.xlim([2013, 2033])
            plt.ylim([0, 100])
            
            color = demo_config['color']
            demo_index = demo_config['index'] - 1
            
            # Plot all simulation runs (full time series)
            for run_data in self.demographic_rates[demo_name]:
                # Extract all simulated values (exclude run_id and r_squared)
                simulated_values = run_data[1:-1]
                if len(simulated_values) == len(self.analysis_years):
                    plt.plot(self.analysis_years, simulated_values, color=color, alpha=0.1)
            
            # Plot observed targets for calibration years only
            calibration_values = [self.target_rates[year][demo_index] for year in self.calibration_years]
            plt.plot(self.calibration_years, calibration_values, color=color, marker='o', 
                    linewidth=5, markersize=8, markerfacecolor="yellow", markeredgewidth=2, 
                    label='Observed (Calibration)')
            
            # Add vertical line to separate calibration from projection
            plt.axvline(x=2023.5, color='red', linestyle='--', alpha=0.7, label='Projection Start')
            
            # Add shaded region for projection years
            plt.axvspan(2023.5, 2032.5, alpha=0.1, color='gray', label='Projection Period')
            
            plt.title(f'HIV+ Rates: {demo_name.capitalize()} (Calibration: 2014-2023, Projection: 2024-2032)')
            plt.legend()
            plt.grid(True, alpha=0.3)
            plt.xticks(range(2014, 2033, 2), rotation=45)
            plt.tight_layout()
            plt.savefig(f'{demo_name}.png', dpi=300, bbox_inches='tight')
            plt.close()

    def process_data_files(self):
        """Process all data files in the batch directory."""
        passed_ids = self.load_passed_ids()
        
        for root, dirs, files in os.walk(self.arg_path_to_batch):
            for filename in files:
                if not filename.endswith('.xls'):
                    continue
                
                filepath = os.path.join(root, filename)
                
                # Process population files
                if 'Population' in filename:
                    run_id = self.extract_run_id(filename, '-Population')
                    if not passed_ids or run_id in passed_ids:
                        self.process_population_file(filepath, run_id)
                
                # Process ART rollout files
                elif 'ARTRollout' in filename:
                    run_id = self.extract_run_id(filename, '-ARTRollout')
                    if not passed_ids or run_id in passed_ids:
                        self.process_art_file(filepath, run_id)

    def run_analysis(self):
        """Run the complete analysis pipeline."""
        print("Starting HIV data analysis...")
        
        # Open output files
        self.open_output_files()
        
        try:
            # Process data files
            self.process_data_files()
            
            # Calculate HIV rates
            self.calculate_hiv_rates()
            
            # Calculate demographic rates and R-squared
            self.calculate_demographic_rates_and_r_squared()
            
            # Calculate aggregate weights
            self.calculate_aggregate_weights()
            
            # Create plots
            self.create_plots()
            
            print("Analysis completed successfully!")
            
        finally:
            # Close output files
            self.close_output_files()


def main():
    """Main function to run the HIV data analysis."""
    if len(sys.argv) != 5:
        print("Usage: python3 hiv_analysis.py <year> <month> <path_to_batch> <generic_filename>")
        print("Example: python3 hiv_analysis.py 2007 600 results/ MIAMI_test0_")
        sys.exit(1)
    
    year = int(sys.argv[1])
    month = int(sys.argv[2])
    path_to_batch = sys.argv[3]
    generic_filename = sys.argv[4]
    
    analyzer = HIVDataAnalyzer(year, month, path_to_batch, generic_filename)
    analyzer.run_analysis()


if __name__ == '__main__':
    main()
