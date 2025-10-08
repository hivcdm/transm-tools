#!/usr/bin/env python3

import sys
import os
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from typing import Dict, List, Tuple, Any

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
            2020: [44.4, 7.7, 44.6, 23.1, 18.4],
            2021: [52.0, 9.9, 62.5, 26.4, 15.5],
            2022: [62.9, 11.1, 68.6, 34.2, 17.0],
            2023: [63.5, 12.6, 88.8, 31.9, 16.6]
        }
        
        # Data containers
        self.population_data = {year: [] for year in self.analysis_years}
        self.diagnosis_data = {year: [] for year in self.analysis_years}
        self.hiv_rates = {year: [] for year in self.analysis_years}
        self.demographic_rates = {demo: [] for demo in self.demographics.keys()}
        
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
        
        # Aggregate weights file
        self.output_files['weights'] = open("HIV_rate_all_weights.txt", 'w')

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
        """Calculate R-squared values for each demographic (only for calibration years)."""
        # Get unique run IDs
        if not self.hiv_rates[self.calibration_years[0]]:
            return
            
        run_ids = [entry[0] for entry in self.hiv_rates[self.calibration_years[0]]]
        
        for i, run_id in enumerate(run_ids):
            # Verify run ID consistency across calibration years
            if not all(self.hiv_rates[year][i][0] == run_id for year in self.calibration_years 
                      if i < len(self.hiv_rates[year])):
                continue
                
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
                
                # Calculate R-squared using only calibration years with targets
                if len(simulated_calibration) == len(observed):
                    r_squared = self.calculate_r_squared(simulated_calibration, observed)
                else:
                    r_squared = 0.0
                
                # Store demographic data (all years + R-squared)
                demo_data = [run_id] + all_simulated + [r_squared]
                self.demographic_rates[demo_name].append(demo_data)
                
                # Write to file
                file_key = f"rate_{demo_name}"
                if file_key in self.output_files:
                    self.output_files[file_key].write('\t'.join(map(str, demo_data)) + '\n')

    def calculate_r_squared(self, simulated: List[float], observed: List[float]) -> float:
        """Calculate R-squared value."""
        simulated = np.array(simulated)
        observed = np.array(observed)
        
        ss_res = np.sum((simulated - observed) ** 2)
        ss_tot = np.sum((simulated - np.mean(simulated)) ** 2)
        
        if ss_tot == 0:
            return 0.0
        return 1.0 - (ss_res / ss_tot)

    def calculate_aggregate_weights(self):
        """Calculate aggregated R-squared values (based on calibration years only)."""
        if not self.demographic_rates['males']:
            return
            
        num_runs = len(self.demographic_rates['males'])
        
        for i in range(num_runs):
            run_id = self.demographic_rates['males'][i][0]
            
            # Verify run ID consistency across demographics
            if not all(self.demographic_rates[demo][i][0] == run_id for demo in self.demographics.keys()):
                continue
            
            # Collect all individual R-squared values (calculated from calibration years)
            individual_r_squared = []
            all_simulated = []
            all_observed = []
            
            for demo_name, demo_config in self.demographics.items():
                demo_data = self.demographic_rates[demo_name][i]
                individual_r_squared.append(demo_data[-1])  # Last element is R-squared
                
                # Add simulated values from calibration years only (exclude run_id and r_squared)
                calibration_data = demo_data[1:len(self.calibration_years)+1]
                all_simulated.extend(calibration_data)
                
                # Add corresponding observed values from calibration years
                demo_index = demo_config['index'] - 1
                all_observed.extend([self.target_rates[year][demo_index] for year in self.calibration_years])
            
            # Calculate average R-squared
            avg_r_squared = np.mean(individual_r_squared)
            
            # Calculate total R-squared across all demographics (calibration years only)
            total_r_squared = self.calculate_r_squared(all_simulated, all_observed)
            
            # Write to weights file
            if 'weights' in self.output_files:
                self.output_files['weights'].write(f"{run_id}\t{avg_r_squared}\t{total_r_squared}\n")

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
