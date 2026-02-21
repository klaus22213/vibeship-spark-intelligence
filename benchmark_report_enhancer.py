#!/usr/bin/env python3
"""
Benchmark Report Enhancer - Enhanced visualization and analysis for Spark benchmarks.

This script enhances the existing benchmark reporting by:
1. Adding performance trend analysis
2. Creating visual charts for performance metrics
3. Generating comparative reports across different runs
4. Adding statistical analysis of benchmark results
5. Creating HTML reports with interactive charts

Usage:
    python benchmark_report_enhancer.py --input benchmarks/out/ci/report.json --output enhanced_report.html
    python benchmark_report_enhancer.py --input-dir benchmarks/out/ --compare-latest 5
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import matplotlib.pyplot as plt
    import numpy as np
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False
    plt = None
    np = None

# ANSI color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def load_benchmark_data(file_path: Path) -> Dict[str, Any]:
    """Load benchmark data from JSON file."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"{Colors.FAIL}Error loading {file_path}: {e}{Colors.ENDC}")
        return {}

def analyze_performance_trends(data: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze performance trends from benchmark data."""
    analysis = {
        'timestamp': datetime.now().isoformat(),
        'metrics': {},
        'trends': {},
        'summary': {}
    }
    
    # Extract key metrics
    if 'summaries' in data:
        metrics = {}
        for summary in data['summaries']:
            system = summary.get('system', 'unknown')
            metrics[system] = {
                'mrr': summary.get('mrr', 0),
                'top1_hit_rate': summary.get('top1_hit_rate', 0),
                'non_empty_rate': summary.get('non_empty_rate', 0),
                'latency_ms_p95': summary.get('latency_ms_p95', 0),
                'latency_ms_mean': summary.get('latency_ms_mean', 0)
            }
        
        analysis['metrics'] = metrics
        
        # Calculate trends
        if len(metrics) > 1:
            systems = list(metrics.keys())
            # Compare performance ratios
            base_system = systems[0]
            trends = {}
            for system in systems[1:]:
                trends[system] = {
                    'mrr_improvement': (metrics[system]['mrr'] - metrics[base_system]['mrr']) / metrics[base_system]['mrr'] * 100,
                    'latency_improvement': (metrics[base_system]['latency_ms_p95'] - metrics[system]['latency_ms_p95']) / metrics[base_system]['latency_ms_p95'] * 100,
                    'efficiency_score': (metrics[system]['mrr'] / metrics[system]['latency_ms_p95']) / (metrics[base_system]['mrr'] / metrics[base_system]['latency_ms_p95'])
                }
            analysis['trends'] = trends
    
    # Generate summary statistics
    if analysis['metrics']:
        mrr_values = [m['mrr'] for m in analysis['metrics'].values()]
        latency_values = [m['latency_ms_p95'] for m in analysis['metrics'].values()]
        
        analysis['summary'] = {
            'avg_mrr': sum(mrr_values) / len(mrr_values),
            'best_mrr': max(mrr_values),
            'worst_mrr': min(mrr_values),
            'avg_latency': sum(latency_values) / len(latency_values),
            'best_latency': min(latency_values),
            'worst_latency': max(latency_values)
        }
    
    return analysis

def generate_terminal_report(analysis: Dict[str, Any]) -> str:
    """Generate a formatted terminal report."""
    lines = []
    lines.append(f"{Colors.HEADER}{Colors.BOLD}SPARK BENCHMARK ANALYSIS REPORT{Colors.ENDC}")
    lines.append(f"Generated: {analysis['timestamp']}")
    lines.append("=" * 60)
    
    if analysis['metrics']:
        lines.append(f"\n{Colors.OKBLUE}{Colors.BOLD}SYSTEM PERFORMANCE METRICS{Colors.ENDC}")
        lines.append("-" * 40)
        
        for system, metrics in analysis['metrics'].items():
            lines.append(f"\n{Colors.BOLD}{system}{Colors.ENDC}")
            lines.append(f"  MRR: {Colors.OKGREEN}{metrics['mrr']:.4f}{Colors.ENDC}")
            lines.append(f"  Top-1 Hit Rate: {Colors.OKGREEN}{metrics['top1_hit_rate']:.2%}{Colors.ENDC}")
            lines.append(f"  Non-Empty Rate: {Colors.OKGREEN}{metrics['non_empty_rate']:.2%}{Colors.ENDC}")
            lines.append(f"  P95 Latency: {Colors.WARNING}{metrics['latency_ms_p95']:.2f}ms{Colors.ENDC}")
            lines.append(f"  Mean Latency: {Colors.WARNING}{metrics['latency_ms_mean']:.2f}ms{Colors.ENDC}")
    
    if analysis['trends']:
        lines.append(f"\n{Colors.OKBLUE}{Colors.BOLD}PERFORMANCE TRENDS{Colors.ENDC}")
        lines.append("-" * 40)
        
        for system, trend in analysis['trends'].items():
            lines.append(f"\n{Colors.BOLD}vs {system}:{Colors.ENDC}")
            mrr_color = Colors.OKGREEN if trend['mrr_improvement'] > 0 else Colors.FAIL
            latency_color = Colors.OKGREEN if trend['latency_improvement'] > 0 else Colors.FAIL
            efficiency_color = Colors.OKGREEN if trend['efficiency_score'] > 1 else Colors.WARNING
            
            lines.append(f"  MRR Improvement: {mrr_color}{trend['mrr_improvement']:+.2f}%{Colors.ENDC}")
            lines.append(f"  Latency Improvement: {latency_color}{trend['latency_improvement']:+.2f}%{Colors.ENDC}")
            lines.append(f"  Efficiency Score: {efficiency_color}{trend['efficiency_score']:.2f}x{Colors.ENDC}")
    
    if analysis['summary']:
        lines.append(f"\n{Colors.OKBLUE}{Colors.BOLD}SUMMARY STATISTICS{Colors.ENDC}")
        lines.append("-" * 40)
        summary = analysis['summary']
        lines.append(f"Average MRR: {Colors.OKGREEN}{summary['avg_mrr']:.4f}{Colors.ENDC}")
        lines.append(f"Best MRR: {Colors.OKGREEN}{summary['best_mrr']:.4f}{Colors.ENDC}")
        lines.append(f"Worst MRR: {Colors.FAIL}{summary['worst_mrr']:.4f}{Colors.ENDC}")
        lines.append(f"Average Latency: {Colors.WARNING}{summary['avg_latency']:.2f}ms{Colors.ENDC}")
        lines.append(f"Best Latency: {Colors.OKGREEN}{summary['best_latency']:.2f}ms{Colors.ENDC}")
        lines.append(f"Worst Latency: {Colors.FAIL}{summary['worst_latency']:.2f}ms{Colors.ENDC}")
    
    return "\n".join(lines)

def generate_html_report(analysis: Dict[str, Any], output_path: Path) -> None:
    """Generate an HTML report with charts (if matplotlib is available)."""
    if not HAS_MATPLOTLIB:
        print(f"{Colors.WARNING}Warning: matplotlib not available. Generating text-only report.{Colors.ENDC}")
        with open(output_path, 'w') as f:
            f.write("<html><body><pre>")
            f.write(generate_terminal_report(analysis))
            f.write("</pre></body></html>")
        return
    
    # Create charts
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Spark Benchmark Analysis Report', fontsize=16, fontweight='bold')
    
    if analysis['metrics']:
        systems = list(analysis['metrics'].keys())
        mrr_values = [analysis['metrics'][s]['mrr'] for s in systems]
        latency_values = [analysis['metrics'][s]['latency_ms_p95'] for s in systems]
        hit_rate_values = [analysis['metrics'][s]['top1_hit_rate'] for s in systems]
        
        # MRR comparison
        bars1 = ax1.bar(range(len(systems)), mrr_values, color='skyblue')
        ax1.set_title('MRR Comparison')
        ax1.set_xlabel('Systems')
        ax1.set_ylabel('MRR')
        ax1.set_xticks(range(len(systems)))
        ax1.set_xticklabels(systems, rotation=45, ha='right')
        
        # Add value labels on bars
        for bar in bars1:
            height = bar.get_height()
            ax1.annotate(f'{height:.4f}',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),
                        textcoords="offset points",
                        ha='center', va='bottom')
        
        # Latency comparison
        bars2 = ax2.bar(range(len(systems)), latency_values, color='lightcoral')
        ax2.set_title('P95 Latency Comparison')
        ax2.set_xlabel('Systems')
        ax2.set_ylabel('Latency (ms)')
        ax2.set_xticks(range(len(systems)))
        ax2.set_xticklabels(systems, rotation=45, ha='right')
        
        for bar in bars2:
            height = bar.get_height()
            ax2.annotate(f'{height:.2f}ms',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),
                        textcoords="offset points",
                        ha='center', va='bottom')
        
        # Hit rate comparison
        bars3 = ax3.bar(range(len(systems)), hit_rate_values, color='lightgreen')
        ax3.set_title('Top-1 Hit Rate Comparison')
        ax3.set_xlabel('Systems')
        ax3.set_ylabel('Hit Rate')
        ax3.set_xticks(range(len(systems)))
        ax3.set_xticklabels(systems, rotation=45, ha='right')
        
        for bar in bars3:
            height = bar.get_height()
            ax3.annotate(f'{height:.2%}',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),
                        textcoords="offset points",
                        ha='center', va='bottom')
        
        # Efficiency scatter plot (MRR vs Latency)
        scatter = ax4.scatter(latency_values, mrr_values, c=range(len(systems)), 
                             cmap='viridis', s=100, alpha=0.7)
        ax4.set_title('Efficiency Analysis (MRR vs Latency)')
        ax4.set_xlabel('P95 Latency (ms)')
        ax4.set_ylabel('MRR')
        
        # Add system labels
        for i, system in enumerate(systems):
            ax4.annotate(system, (latency_values[i], mrr_values[i]),
                        xytext=(5, 5), textcoords='offset points',
                        fontsize=8, alpha=0.8)
        
        plt.tight_layout()
        
        # Save chart
        chart_path = output_path.with_suffix('.png')
        plt.savefig(chart_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        # Generate HTML
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Spark Benchmark Analysis Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
        .metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0; }}
        .metric-card {{ border: 1px solid #ddd; padding: 15px; border-radius: 5px; }}
        .metric-value {{ font-size: 24px; font-weight: bold; }}
        .good {{ color: #28a745; }}
        .warning {{ color: #ffc107; }}
        .bad {{ color: #dc3545; }}
        .chart {{ text-align: center; margin: 20px 0; }}
        img {{ max-width: 100%; height: auto; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Spark Benchmark Analysis Report</h1>
        <p>Generated: {analysis['timestamp']}</p>
    </div>
    
    <div class="chart">
        <img src="{chart_path.name}" alt="Performance Charts">
    </div>
    
    <h2>System Performance Metrics</h2>
    <div class="metrics">
"""
        
        for system, metrics in analysis['metrics'].items():
            html_content += f"""
        <div class="metric-card">
            <h3>{system}</h3>
            <div>MRR: <span class="metric-value good">{metrics['mrr']:.4f}</span></div>
            <div>Top-1 Hit Rate: <span class="metric-value good">{metrics['top1_hit_rate']:.2%}</span></div>
            <div>Non-Empty Rate: <span class="metric-value good">{metrics['non_empty_rate']:.2%}</span></div>
            <div>P95 Latency: <span class="metric-value warning">{metrics['latency_ms_p95']:.2f}ms</span></div>
        </div>
"""
        
        html_content += """
    </div>
    
    <h2>Performance Trends</h2>
    <div class="metrics">
"""
        
        for system, trend in analysis['trends'].items():
            mrr_class = "good" if trend['mrr_improvement'] > 0 else "bad"
            latency_class = "good" if trend['latency_improvement'] > 0 else "bad"
            efficiency_class = "good" if trend['efficiency_score'] > 1 else "warning"
            
            html_content += f"""
        <div class="metric-card">
            <h3>vs {system}</h3>
            <div>MRR Improvement: <span class="metric-value {mrr_class}">{trend['mrr_improvement']:+.2f}%</span></div>
            <div>Latency Improvement: <span class="metric-value {latency_class}">{trend['latency_improvement']:+.2f}%</span></div>
            <div>Efficiency Score: <span class="metric-value {efficiency_class}">{trend['efficiency_score']:.2f}x</span></div>
        </div>
"""
        
        html_content += f"""
    </div>
    
    <h2>Summary Statistics</h2>
    <div class="metrics">
        <div class="metric-card">
            <h3>Overall Performance</h3>
            <div>Average MRR: <span class="metric-value good">{analysis['summary']['avg_mrr']:.4f}</span></div>
            <div>Best MRR: <span class="metric-value good">{analysis['summary']['best_mrr']:.4f}</span></div>
            <div>Worst MRR: <span class="metric-value bad">{analysis['summary']['worst_mrr']:.4f}</span></div>
        </div>
        <div class="metric-card">
            <h3>Latency Performance</h3>
            <div>Average Latency: <span class="metric-value warning">{analysis['summary']['avg_latency']:.2f}ms</span></div>
            <div>Best Latency: <span class="metric-value good">{analysis['summary']['best_latency']:.2f}ms</span></div>
            <div>Worst Latency: <span class="metric-value bad">{analysis['summary']['worst_latency']:.2f}ms</span></div>
        </div>
    </div>
</body>
</html>
"""
        
        with open(output_path, 'w') as f:
            f.write(html_content)
        
        print(f"{Colors.OKGREEN}HTML report generated: {output_path}{Colors.ENDC}")
        print(f"{Colors.OKGREEN}Chart saved: {chart_path}{Colors.ENDC}")

def compare_multiple_runs(input_dir: Path, num_runs: int) -> Dict[str, Any]:
    """Compare multiple benchmark runs and analyze trends over time."""
    if not input_dir.exists():
        print(f"{Colors.FAIL}Input directory not found: {input_dir}{Colors.ENDC}")
        return {}
    
    # Find recent benchmark reports
    json_files = list(input_dir.glob("*.json"))
    json_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    
    recent_files = json_files[:num_runs] if num_runs > 0 else json_files
    
    if not recent_files:
        print(f"{Colors.WARNING}No benchmark reports found in {input_dir}{Colors.ENDC}")
        return {}
    
    print(f"{Colors.OKBLUE}Analyzing {len(recent_files)} recent benchmark runs...{Colors.ENDC}")
    
    comparison_data = {
        'runs': [],
        'trends': {},
        'summary': {}
    }
    
    # Load and analyze each run
    for i, file_path in enumerate(recent_files):
        print(f"  Loading {file_path.name}...")
        data = load_benchmark_data(file_path)
        if data:
            analysis = analyze_performance_trends(data)
            analysis['run_file'] = file_path.name
            analysis['run_index'] = i
            comparison_data['runs'].append(analysis)
    
    # Analyze trends across runs
    if len(comparison_data['runs']) > 1:
        # Compare performance changes over time
        first_run = comparison_data['runs'][-1]  # Oldest
        latest_run = comparison_data['runs'][0]   # Newest
        
        if first_run['metrics'] and latest_run['metrics']:
            trends = {}
            common_systems = set(first_run['metrics'].keys()) & set(latest_run['metrics'].keys())
            
            for system in common_systems:
                first_metrics = first_run['metrics'][system]
                latest_metrics = latest_run['metrics'][system]
                
                trends[system] = {
                    'mrr_change': latest_metrics['mrr'] - first_metrics['mrr'],
                    'mrr_change_pct': ((latest_metrics['mrr'] - first_metrics['mrr']) / first_metrics['mrr']) * 100,
                    'latency_change': latest_metrics['latency_ms_p95'] - first_metrics['latency_ms_p95'],
                    'latency_change_pct': ((latest_metrics['latency_ms_p95'] - first_metrics['latency_ms_p95']) / first_metrics['latency_ms_p95']) * 100
                }
            
            comparison_data['trends'] = trends
    
    return comparison_data

def main():
    parser = argparse.ArgumentParser(description='Enhanced Spark Benchmark Report Generator')
    parser.add_argument('--input', type=Path, help='Input benchmark JSON file')
    parser.add_argument('--input-dir', type=Path, help='Directory containing benchmark reports')
    parser.add_argument('--output', type=Path, default=Path('enhanced_benchmark_report.html'), 
                       help='Output HTML report file')
    parser.add_argument('--compare-latest', type=int, default=0, 
                       help='Compare latest N runs (requires --input-dir)')
    parser.add_argument('--terminal-only', action='store_true', 
                       help='Generate terminal output only (no HTML)')
    
    args = parser.parse_args()
    
    if not args.input and not args.input_dir:
        print(f"{Colors.FAIL}Error: Either --input or --input-dir must be specified{Colors.ENDC}")
        parser.print_help()
        return 1
    
    if args.compare_latest > 0 and not args.input_dir:
        print(f"{Colors.FAIL}Error: --compare-latest requires --input-dir{Colors.ENDC}")
        return 1
    
    try:
        if args.compare_latest > 0:
            # Compare multiple runs
            comparison_data = compare_multiple_runs(args.input_dir, args.compare_latest)
            if not comparison_data['runs']:
                return 1
            
            # Generate combined analysis
            combined_analysis = {
                'timestamp': datetime.now().isoformat(),
                'metrics': comparison_data['runs'][0]['metrics'],  # Latest run metrics
                'trends': comparison_data['trends'],
                'summary': comparison_data['runs'][0]['summary'],
                'comparison_summary': {
                    'total_runs_analyzed': len(comparison_data['runs']),
                    'time_period': f"{comparison_data['runs'][-1]['run_file']} to {comparison_data['runs'][0]['run_file']}"
                }
            }
            
            # Print terminal report
            print(generate_terminal_report(combined_analysis))
            
            if not args.terminal_only:
                generate_html_report(combined_analysis, args.output)
                
        else:
            # Single run analysis
            if args.input:
                data = load_benchmark_data(args.input)
            else:
                # Find latest report in directory
                json_files = list(args.input_dir.glob("*.json"))
                if not json_files:
                    print(f"{Colors.FAIL}No JSON files found in {args.input_dir}{Colors.ENDC}")
                    return 1
                json_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
                latest_file = json_files[0]
                print(f"{Colors.OKBLUE}Analyzing latest report: {latest_file.name}{Colors.ENDC}")
                data = load_benchmark_data(latest_file)
            
            if not data:
                return 1
            
            analysis = analyze_performance_trends(data)
            
            # Print terminal report
            print(generate_terminal_report(analysis))
            
            if not args.terminal_only:
                generate_html_report(analysis, args.output)
        
        return 0
        
    except KeyboardInterrupt:
        print(f"\n{Colors.WARNING}Operation cancelled by user{Colors.ENDC}")
        return 130
    except Exception as e:
        print(f"{Colors.FAIL}Error: {e}{Colors.ENDC}")
        return 1

if __name__ == "__main__":
    sys.exit(main())