#!/usr/bin/env python3
"""
Main script to run the AI adoption forecasting pipeline.

This script provides a command-line interface to execute the complete
7-stage pipeline for explainable zero-shot forecasting of AI adoption trends.
"""

import argparse
import sys
import logging
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.pipeline import run_ai_forecasting_pipeline
from src.config import Config

def setup_logging(log_level: str = "INFO"):
    """Setup logging configuration."""
    numeric_level = getattr(logging, log_level.upper(), None)
    if not isinstance(numeric_level, int):
        raise ValueError(f'Invalid log level: {log_level}')
    
    logging.basicConfig(
        level=numeric_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('pipeline.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def create_custom_config(args) -> Config:
    """Create configuration from command line arguments."""
    config = Config()
    
    # Override config with command line arguments
    if args.keywords:
        config.data.trends_keywords = args.keywords.split(',')
    
    if args.horizons:
        config.model.horizons = [int(h) for h in args.horizons.split(',')]
    
    if args.chronos_model:
        config.model.chronos_model = args.chronos_model
    
    if args.output_dir:
        config.results_dir = args.output_dir
    
    if args.device:
        config.device = args.device
    
    return config

def main():
    """Main function to run the pipeline."""
    parser = argparse.ArgumentParser(
        description="AI Adoption Forecasting Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run with default settings
  python run_pipeline.py
  
  # Custom keywords and horizons
  python run_pipeline.py --keywords "ChatGPT,GPT-4,Claude" --horizons "3,6"
  
  # Use different Chronos model
  python run_pipeline.py --chronos-model "amazon/chronos-t5-base"
  
  # Specify output directory
  python run_pipeline.py --output-dir "./my_results"
        """
    )
    
    # Configuration arguments
    parser.add_argument(
        '--keywords',
        type=str,
        help='Comma-separated list of Google Trends keywords (default: AI-related terms)'
    )
    
    parser.add_argument(
        '--horizons',
        type=str,
        help='Comma-separated forecast horizons in months (default: 3,6,12)'
    )
    
    parser.add_argument(
        '--chronos-model',
        type=str,
        help='Chronos model to use (default: amazon/chronos-t5-large)'
    )
    
    parser.add_argument(
        '--output-dir',
        type=str,
        help='Output directory for results (default: ./results)'
    )
    
    parser.add_argument(
        '--device',
        type=str,
        choices=['cuda', 'cpu'],
        help='Device to use for computation (default: cuda if available)'
    )
    
    # Runtime arguments
    parser.add_argument(
        '--log-level',
        type=str,
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Logging level (default: INFO)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show configuration without running pipeline'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level)
    logger = logging.getLogger(__name__)
    
    try:
        # Create configuration
        config = create_custom_config(args)
        
        # Display configuration
        print("=" * 80)
        print("AI ADOPTION FORECASTING PIPELINE")
        print("=" * 80)
        print(f"Keywords: {config.data.trends_keywords}")
        print(f"arXiv categories: {config.data.arxiv_categories}")
        print(f"Forecast horizons: {config.model.horizons} months")
        print(f"Chronos model: {config.model.chronos_model}")
        print(f"Output directory: {config.results_dir}")
        print(f"Device: {config.device}")
        print("=" * 80)
        
        if args.dry_run:
            print("DRY RUN - Configuration displayed, pipeline not executed.")
            return
        
        # Confirm execution
        response = input("\nProceed with pipeline execution? (y/N): ")
        if response.lower() not in ['y', 'yes']:
            print("Pipeline execution cancelled.")
            return
        
        # Run pipeline
        logger.info("Starting AI adoption forecasting pipeline")
        results = run_ai_forecasting_pipeline(config)
        
        print("\n" + "=" * 80)
        print("PIPELINE COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        print(f"Results saved to: {config.results_dir}")
        print(f"Total runtime: {results['metadata']['total_runtime_seconds']:.1f} seconds")
        print("Check the generated files for detailed results and visualizations.")
        
    except KeyboardInterrupt:
        logger.info("Pipeline interrupted by user")
        print("\nPipeline interrupted by user.")
        sys.exit(1)
        
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        print(f"\nPipeline failed: {e}")
        print("Check pipeline.log for detailed error information.")
        sys.exit(1)

if __name__ == "__main__":
    main()