#!/usr/bin/env python3
"""
Demonstration script for the Benchmark Report Enhancer.

This script creates sample benchmark data and demonstrates all features
of the benchmark report enhancer tool.
"""

import benchmark_report_enhancer as bre
import json
import tempfile
from pathlib import Path
import sys

# Add current directory to path to import the enhancer
sys.path.append('.')


def create_sample_benchmark_data():
    """Create realistic sample benchmark data for demonstration."""
    return {
        "summaries": [
            {
                "system": "vibecoding-r1",
                "mrr": 0.8421,
                "top1_hit_rate": 0.8421,
                "non_empty_rate": 0.9532,
                "latency_ms_p95": 142.5,
                "latency_ms_mean": 87.3,
                "total_queries": 1000,
                "successful_queries": 842
            },
            {
                "system": "vibecoding-r2",
                "mrr": 0.8653,
                "top1_hit_rate": 0.8653,
                "non_empty_rate": 0.9678,
                "latency_ms_p95": 138.7,
                "latency_ms_mean": 84.2,
                "total_queries": 1000,
                "successful_queries": 865
            },
            {
                "system": "marketing-core",
                "mrr": 0.7894,
                "top1_hit_rate": 0.7894,
                "non_empty_rate": 0.9215,
                "latency_ms_p95": 125.8,
                "latency_ms_mean": 76.4,
                "total_queries": 1000,
                "successful_queries": 789
            },
            {
                "system": "game-dev-optimized",
                "mrr": 0.8150,
                "top1_hit_rate": 0.8150,
                "non_empty_rate": 0.9347,
                "latency_ms_p95": 138.2,
                "latency_ms_mean": 82.1,
                "total_queries": 1000,
                "successful_queries": 815
            },
            {
                "system": "bench-core-standard",
                "mrr": 0.7562,
                "top1_hit_rate": 0.7562,
                "non_empty_rate": 0.8934,
                "latency_ms_p95": 115.3,
                "latency_ms_mean": 71.8,
                "total_queries": 1000,
                "successful_queries": 756
            }
        ],
        "metadata": {
            "benchmark_date": "2026-02-21",
            "test_dataset": "comprehensive_v2",
            "memory_size": "5000_items",
            "query_count": 520,
            "phases": 8
        }
    }


def create_multiple_runs():
    """Create multiple benchmark runs with simulated performance improvements."""
    runs = []
    base_data = create_sample_benchmark_data()

    # Simulate 5 runs with gradual improvements
    for run_num in range(5):
        run_data = {"summaries": []}
        improvement_factor = 1 + (run_num * 0.02)  # 2% improvement per run

        for summary in base_data["summaries"]:
            modified_summary = summary.copy()
            # Apply gradual improvements
            modified_summary["mrr"] = min(
                0.95, summary["mrr"] * improvement_factor)
            modified_summary["latency_ms_p95"] = max(
                50, summary["latency_ms_p95"] * (1 - run_num * 0.01))
            modified_summary["latency_ms_mean"] = max(
                30, summary["latency_ms_mean"] * (1 - run_num * 0.01))
            run_data["summaries"].append(modified_summary)

        runs.append(run_data)

    return runs


def demonstrate_single_analysis():
    """Demonstrate single benchmark analysis."""
    print("=== SINGLE BENCHMARK ANALYSIS DEMONSTRATION ===\n")

    # Create sample data
    sample_data = create_sample_benchmark_data()

    # Analyze the data
    analysis = bre.analyze_performance_trends(sample_data)

    # Generate terminal report
    report = bre.generate_terminal_report(analysis)
    print(report)

    print("\n" + "="*60)
    print("Analysis completed successfully!")
    print("="*60 + "\n")


def demonstrate_multi_run_comparison():
    """Demonstrate multi-run comparison analysis."""
    print("=== MULTI-RUN COMPARISON DEMONSTRATION ===\n")

    # Create temporary directory for demo files
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        # Create multiple run files
        runs = create_multiple_runs()
        run_files = []

        for i, run_data in enumerate(runs):
            run_file = temp_path / f"benchmark_run_{i:02d}.json"
            with open(run_file, 'w') as f:
                json.dump(run_data, f)
            run_files.append(run_file)
            print(f"Created: {run_file.name}")

        print(f"\nAnalyzing {len(run_files)} benchmark runs...")

        # Perform comparison
        comparison_data = bre.compare_multiple_runs(temp_path, len(runs))

        if comparison_data['runs']:
            # Generate combined analysis from the latest run
            latest_analysis = comparison_data['runs'][0]
            latest_analysis['comparison_summary'] = {
                'total_runs_analyzed': len(comparison_data['runs']),
                'time_period': f"Run 00 to Run {len(runs)-1:02d}"
            }

            # Generate report
            report = bre.generate_terminal_report(latest_analysis)
            print(report)

            print("\n" + "="*60)
            print("Multi-run comparison completed successfully!")
            print("="*60 + "\n")


def demonstrate_html_generation():
    """Demonstrate HTML report generation."""
    print("=== HTML REPORT GENERATION DEMONSTRATION ===\n")

    # Create sample data
    sample_data = create_sample_benchmark_data()
    analysis = bre.analyze_performance_trends(sample_data)

    # Create output file in current directory
    output_file = Path("spark_benchmark_demo_report.html")

    print(f"Generating HTML report: {output_file}")
    bre.generate_html_report(analysis, output_file)

    if output_file.exists():
        print(f"✓ HTML report generated successfully: {output_file}")
        print(f"  Size: {output_file.stat().st_size} bytes")

        # Also check if chart was generated
        chart_file = output_file.with_suffix('.png')
        if chart_file.exists():
            print(f"✓ Performance chart generated: {chart_file}")
            print(f"  Size: {chart_file.stat().st_size} bytes")
    else:
        print("✗ Failed to generate HTML report")

    print("\n" + "="*60)
    print("HTML generation demonstration completed!")
    print("="*60 + "\n")


def main():
    """Main demonstration function."""
    print("SPARK BENCHMARK REPORT ENHANCER - DEMONSTRATION")
    print("=" * 60)
    print("This demonstration shows the capabilities of the enhanced benchmark reporting tool.")
    print()

    try:
        # Run all demonstrations
        demonstrate_single_analysis()
        demonstrate_multi_run_comparison()
        demonstrate_html_generation()

        print("\n" + "🎉 ALL DEMONSTRATIONS COMPLETED SUCCESSFULLY! 🎉")
        print("\nTo use this tool in your workflow:")
        print("1. Run your benchmarks to generate JSON output")
        print("2. Execute: python benchmark_report_enhancer.py --input your_benchmark.json")
        print("3. View the enhanced analysis in terminal or HTML format")
        print("4. For multiple runs: python benchmark_report_enhancer.py --input-dir benchmarks/ --compare-latest 5")

    except Exception as e:
        print(f"\n❌ Error during demonstration: {e}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
