# Spark Benchmark Report Enhancer

## Overview

This contribution enhances the Spark benchmarking system by providing advanced analysis and visualization capabilities for benchmark results.

## Features

### Enhanced Analysis

- **Performance Trend Analysis**: Automatically compares performance metrics across different systems
- **Statistical Summaries**: Generates comprehensive statistics including averages, best/worst performers
- **Efficiency Scoring**: Calculates efficiency ratios (MRR/latency) to identify optimal configurations
- **Multi-run Comparison**: Compare performance trends across multiple benchmark runs over time

### Visualization

- **Terminal Reports**: Color-coded, formatted terminal output with clear performance indicators
- **HTML Reports**: Interactive HTML reports with embedded charts and visualizations
- **Performance Charts**: Bar charts comparing MRR, latency, and hit rates across systems
- **Efficiency Analysis**: Scatter plots showing the trade-off between performance and latency

### Integration

- **GitHub Workflow Compatible**: Designed to work with existing CI/CD pipelines
- **Post-Processing Tool**: Can be integrated into the existing `post_run_comment_github.py` workflow
- **Flexible Input**: Works with existing benchmark JSON output formats

## Installation

```bash
# Clone the repository
git clone https://github.com/vibeforge1111/vibeship-spark-intelligence.git
cd vibeship-spark-intelligence

# Install dependencies (optional, for enhanced visualization)
pip install matplotlib numpy
```

## Usage

### Basic Analysis

```bash
# Analyze a single benchmark report
python benchmark_report_enhancer.py --input benchmarks/out/ci/report.json

# Generate HTML report
python benchmark_report_enhancer.py --input benchmarks/out/ci/report.json --output my_report.html
```

### Multi-run Comparison

```bash
# Compare the latest 5 benchmark runs
python benchmark_report_enhancer.py --input-dir benchmarks/out/ --compare-latest 5

# Generate comparison report
python benchmark_report_enhancer.py --input-dir benchmarks/out/ --compare-latest 5 --output comparison_report.html
```

### Terminal-only Mode

```bash
# Generate terminal output only (no HTML/charts)
python benchmark_report_enhancer.py --input benchmarks/out/ci/report.json --terminal-only
```

## Output Examples

### Terminal Output

```
SPARK BENCHMARK ANALYSIS REPORT
Generated: 2026-02-21T22:15:30.123456
============================================================

SYSTEM PERFORMANCE METRICS
----------------------------------------
vibecoding
  MRR: 0.8421
  Top-1 Hit Rate: 84.21%
  Non-Empty Rate: 95.32%
  P95 Latency: 142.5ms
  Mean Latency: 87.3ms

marketing
  MRR: 0.7894
  Top-1 Hit Rate: 78.94%
  Non-Empty Rate: 92.15%
  P95 Latency: 125.8ms
  Mean Latency: 76.4ms

PERFORMANCE TRENDS
----------------------------------------
vs marketing:
  MRR Improvement: +6.67%
  Latency Improvement: +11.73%
  Efficiency Score: 1.19x

SUMMARY STATISTICS
----------------------------------------
Average MRR: 0.8158
Best MRR: 0.8421
Worst MRR: 0.7894
Average Latency: 134.15ms
Best Latency: 125.80ms
Worst Latency: 142.50ms
```

### HTML Report Features

- Interactive charts comparing system performance
- Color-coded performance indicators (green = good, yellow = warning, red = poor)
- Detailed metrics breakdown for each system
- Performance trend analysis over time
- Exportable charts in PNG format

## Integration with Existing Workflows

### GitHub Actions Integration

Add this to your workflow to automatically generate enhanced reports:

```yaml
- name: Generate Enhanced Benchmark Report
  run: |
    python benchmark_report_enhancer.py --input benchmarks/out/ci/report.json --output enhanced_report.html

- name: Upload Enhanced Report
  uses: actions/upload-artifact@v4
  with:
    name: enhanced-benchmark-report
    path: enhanced_report.html
```

### Post-Comment Integration

The enhanced reports can be referenced in GitHub comments by modifying the existing `post_run_comment_github.py`:

```python
# In post_run_comment_github.py, add enhanced report link
enhanced_report_url = "link_to_enhanced_report.html"
body += f"\n[Enhanced Analysis Report]({enhanced_report_url})"
```

## Dependencies

### Required

- Python 3.8+
- Standard library modules (json, argparse, datetime, pathlib)

### Optional (for enhanced visualization)

- matplotlib >= 3.5.0
- numpy >= 1.21.0

Install optional dependencies:

```bash
pip install matplotlib numpy
```

## File Structure

```
benchmark_report_enhancer.py    # Main script
README.md                       # This file
```

## Contributing

This tool follows the Spark project's contribution guidelines:

- Small, focused changes
- Clear documentation
- Backward compatibility
- Performance considerations

## License

MIT License - same as the main Spark project.

## Author

Benchmark Report Enhancer contribution for Spark Intelligence
