#!/usr/bin/env python3
"""
Test suite for the Benchmark Report Enhancer.

This test validates the core functionality of the benchmark report enhancer
including data loading, analysis, and report generation.
"""

import benchmark_report_enhancer as bre
import json
import tempfile
import unittest
from pathlib import Path
from datetime import datetime
from unittest.mock import patch, mock_open

# Import the module to test
import sys
sys.path.append('.')  # Add current directory to path


class TestBenchmarkReportEnhancer(unittest.TestCase):

    def setUp(self):
        """Set up test data."""
        self.sample_benchmark_data = {
            "summaries": [
                {
                    "system": "vibecoding",
                    "mrr": 0.8421,
                    "top1_hit_rate": 0.8421,
                    "non_empty_rate": 0.9532,
                    "latency_ms_p95": 142.5,
                    "latency_ms_mean": 87.3
                },
                {
                    "system": "marketing",
                    "mrr": 0.7894,
                    "top1_hit_rate": 0.7894,
                    "non_empty_rate": 0.9215,
                    "latency_ms_p95": 125.8,
                    "latency_ms_mean": 76.4
                },
                {
                    "system": "game_dev",
                    "mrr": 0.8150,
                    "top1_hit_rate": 0.8150,
                    "non_empty_rate": 0.9347,
                    "latency_ms_p95": 138.2,
                    "latency_ms_mean": 82.1
                }
            ]
        }

        # Create temporary directory for test files
        self.test_dir = Path(tempfile.mkdtemp())
        self.sample_file = self.test_dir / "test_benchmark.json"

        # Write sample data to file
        with open(self.sample_file, 'w') as f:
            json.dump(self.sample_benchmark_data, f)

    def test_load_benchmark_data(self):
        """Test loading benchmark data from JSON file."""
        data = bre.load_benchmark_data(self.sample_file)
        self.assertEqual(data, self.sample_benchmark_data)

        # Test loading non-existent file
        non_existent = self.test_dir / "non_existent.json"
        data = bre.load_benchmark_data(non_existent)
        self.assertEqual(data, {})

    def test_analyze_performance_trends(self):
        """Test performance trend analysis."""
        analysis = bre.analyze_performance_trends(self.sample_benchmark_data)

        # Check that analysis contains expected keys
        self.assertIn('timestamp', analysis)
        self.assertIn('metrics', analysis)
        self.assertIn('trends', analysis)
        self.assertIn('summary', analysis)

        # Check metrics extraction
        self.assertEqual(len(analysis['metrics']), 3)
        self.assertIn('vibecoding', analysis['metrics'])
        self.assertIn('marketing', analysis['metrics'])
        self.assertIn('game_dev', analysis['metrics'])

        # Check specific metric values
        self.assertEqual(analysis['metrics']['vibecoding']['mrr'], 0.8421)
        self.assertEqual(analysis['metrics']
                         ['marketing']['latency_ms_p95'], 125.8)

        # Check trends calculation
        self.assertIn('marketing', analysis['trends'])
        self.assertIn('game_dev', analysis['trends'])

        # Check summary statistics
        self.assertIn('avg_mrr', analysis['summary'])
        self.assertIn('best_mrr', analysis['summary'])
        self.assertIn('avg_latency', analysis['summary'])

        # Verify calculated values
        expected_avg_mrr = (0.8421 + 0.7894 + 0.8150) / 3
        self.assertAlmostEqual(
            analysis['summary']['avg_mrr'], expected_avg_mrr, places=4)

        expected_best_mrr = max(0.8421, 0.7894, 0.8150)
        self.assertEqual(analysis['summary']['best_mrr'], expected_best_mrr)

    def test_generate_terminal_report(self):
        """Test terminal report generation."""
        analysis = bre.analyze_performance_trends(self.sample_benchmark_data)
        report = bre.generate_terminal_report(analysis)

        # Check that report contains expected sections
        self.assertIn('SPARK BENCHMARK ANALYSIS REPORT', report)
        self.assertIn('SYSTEM PERFORMANCE METRICS', report)
        self.assertIn('PERFORMANCE TRENDS', report)
        self.assertIn('SUMMARY STATISTICS', report)

        # Check that specific systems are mentioned
        self.assertIn('vibecoding', report)
        self.assertIn('marketing', report)
        self.assertIn('game_dev', report)

        # Check that metrics are included
        self.assertIn('MRR:', report)
        self.assertIn('Latency:', report)
        self.assertIn('Hit Rate:', report)

    def test_compare_multiple_runs(self):
        """Test multi-run comparison functionality."""
        # Create multiple test files with different timestamps
        test_files = []
        for i in range(3):
            test_file = self.test_dir / f"benchmark_run_{i}.json"
            # Modify MRR slightly for each run to simulate improvement
            modified_data = self.sample_benchmark_data.copy()
            for summary in modified_data['summaries']:
                summary['mrr'] += i * 0.01  # 1% improvement per run
            with open(test_file, 'w') as f:
                json.dump(modified_data, f)
            test_files.append(test_file)

        # Test comparison functionality
        comparison_data = bre.compare_multiple_runs(self.test_dir, 3)

        self.assertIn('runs', comparison_data)
        self.assertEqual(len(comparison_data['runs']), 3)
        self.assertIn('trends', comparison_data)
        self.assertIn('summary', comparison_data)

        # Check that trends were calculated
        if comparison_data['trends']:
            for system in ['vibecoding', 'marketing', 'game_dev']:
                if system in comparison_data['trends']:
                    self.assertIn(
                        'mrr_change', comparison_data['trends'][system])
                    self.assertIn('latency_change',
                                  comparison_data['trends'][system])

    def test_empty_data_handling(self):
        """Test handling of empty or invalid data."""
        empty_data = {}
        analysis = bre.analyze_performance_trends(empty_data)

        # Should handle empty data gracefully
        self.assertIn('timestamp', analysis)
        self.assertEqual(analysis['metrics'], {})
        self.assertEqual(analysis['trends'], {})
        self.assertEqual(analysis['summary'], {})

    def test_invalid_json_handling(self):
        """Test handling of invalid JSON files."""
        # Create invalid JSON file
        invalid_file = self.test_dir / "invalid.json"
        with open(invalid_file, 'w') as f:
            f.write("invalid json content")

        data = bre.load_benchmark_data(invalid_file)
        self.assertEqual(data, {})

    def test_color_codes_in_terminal_report(self):
        """Test that terminal report includes color codes."""
        analysis = bre.analyze_performance_trends(self.sample_benchmark_data)
        report = bre.generate_terminal_report(analysis)

        # Check for color codes
        self.assertIn(bre.Colors.HEADER, report)
        self.assertIn(bre.Colors.OKBLUE, report)
        self.assertIn(bre.Colors.OKGREEN, report)
        self.assertIn(bre.Colors.WARNING, report)
        self.assertIn(bre.Colors.ENDC, report)

    def test_html_report_generation(self):
        """Test HTML report generation (basic functionality)."""
        analysis = bre.analyze_performance_trends(self.sample_benchmark_data)
        output_file = self.test_dir / "test_report.html"

        # Test with terminal-only mode first
        with patch('builtins.print') as mock_print:
            bre.generate_html_report(analysis, output_file)
            # Should generate HTML content
            self.assertTrue(output_file.exists())

            # Check basic HTML structure
            content = output_file.read_text()
            self.assertIn('<html>', content)
            self.assertIn('<body>', content)
            self.assertIn('Spark Benchmark Analysis Report', content)

    def tearDown(self):
        """Clean up test files."""
        import shutil
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)


if __name__ == '__main__':
    # Run tests
    unittest.main(verbosity=2)
