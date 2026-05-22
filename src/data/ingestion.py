"""Data ingestion module for Google Trends and arXiv data."""

import os
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import logging
from pathlib import Path

# Google Trends
from pytrends.request import TrendReq

# arXiv
import arxiv

logger = logging.getLogger(__name__)

# GitHub
from src.data.github_ingestion import GitHubAIIngester
# AI funding + jobs (synthetic fallback with optional CSV support)
from src.data.funding_ingestion import AIFundingIngester
from src.data.jobs_ingestion import AIJobsIngester

class GoogleTrendsIngester:
    """Handles Google Trends data ingestion with caching."""
    
    def __init__(self, cache_dir: str = "data/cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.pytrends = None

    def _get_pytrends(self):
        """Create the pytrends client lazily so API startup does not depend on Google/proxy availability."""
        if self.pytrends is None:
            self.pytrends = TrendReq(hl='en-US', tz=360)
        return self.pytrends
        
    def get_trends_data(self, 
                       keywords: List[str], 
                       timeframe: str = "2004-01-01 2025-03-31",
                       geo: str = "",
                       use_cache: bool = True) -> pd.DataFrame:
        """
        Fetch Google Trends data for specified keywords.
        
        Args:
            keywords: List of search terms
            timeframe: Date range in format "YYYY-MM-DD YYYY-MM-DD"
            geo: Geographic region (empty for worldwide)
            use_cache: Whether to use cached data if available
            
        Returns:
            DataFrame with trends data indexed by date
        """
        cache_key = f"trends_{'_'.join(keywords)}_{timeframe}_{geo}".replace(' ', '_')
        cache_file = self.cache_dir / f"{cache_key}.csv"
        
        if use_cache and cache_file.exists():
            logger.info(f"Loading cached trends data from {cache_file}")
            return pd.read_csv(cache_file, index_col=0, parse_dates=True)
        
        logger.info(f"Fetching trends data for keywords: {keywords}")
        
        try:
            pytrends = self._get_pytrends()
            # Build payload
            pytrends.build_payload(
                kw_list=keywords,
                cat=0,
                timeframe=timeframe,
                geo=geo,
                gprop=''
            )
            
            # Get interest over time
            trends_df = pytrends.interest_over_time()
            
            if trends_df.empty:
                raise ValueError("No trends data returned")
            
            # Remove 'isPartial' column if present
            if 'isPartial' in trends_df.columns:
                trends_df = trends_df.drop('isPartial', axis=1)
            
            # Cache the results
            trends_df.to_csv(cache_file)
            logger.info(f"Cached trends data to {cache_file}")
            
            return trends_df
            
        except Exception as e:
            logger.error(f"Error fetching trends data: {e}")
            raise

class ArxivIngester:
    """Handles arXiv paper submission data ingestion."""
    
    def __init__(self, cache_dir: str = "data/cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
    def get_arxiv_counts(self,
                        categories: List[str],
                        start_date: str = "2000-01-01",
                        end_date: str = "2025-02-28",
                        use_cache: bool = True) -> pd.DataFrame:
        """
        Get monthly arXiv submission counts for specified categories.
        
        Args:
            categories: List of arXiv categories (e.g., ['cs.AI', 'cs.LG'])
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            use_cache: Whether to use cached data if available
            
        Returns:
            DataFrame with monthly submission counts
        """
        cache_key = f"arxiv_{'_'.join(categories)}_{start_date}_{end_date}"
        cache_file = self.cache_dir / f"{cache_key}.csv"
        
        if use_cache and cache_file.exists():
            logger.info(f"Loading cached arXiv data from {cache_file}")
            return pd.read_csv(cache_file, index_col=0, parse_dates=True)
        
        logger.info(f"Fetching arXiv data for categories: {categories}")
        
        # Create date range
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        
        # Generate monthly date range
        date_range = pd.date_range(start=start_dt, end=end_dt, freq='MS')
        
        # Initialize results DataFrame
        results = pd.DataFrame(index=date_range, columns=categories)
        results = results.fillna(0)
        
        for category in categories:
            logger.info(f"Processing category: {category}")
            
            try:
                # Query arXiv for this category
                search = arxiv.Search(
                    query=f"cat:{category}",
                    max_results=None,  # Get all results
                    sort_by=arxiv.SortCriterion.SubmittedDate,
                    sort_order=arxiv.SortOrder.Ascending
                )
                
                # Count submissions by month
                monthly_counts = {}
                
                for paper in search.results():
                    # Get submission date
                    submit_date = paper.published.replace(tzinfo=None).replace(day=1)  # Remove timezone and set to first day of month
                    
                    if submit_date < start_dt or submit_date > end_dt:
                        continue
                    
                    # Count submissions
                    if submit_date not in monthly_counts:
                        monthly_counts[submit_date] = 0
                    monthly_counts[submit_date] += 1
                
                # Fill in the results
                for date, count in monthly_counts.items():
                    if date in results.index:
                        results.loc[date, category] = count
                        
            except Exception as e:
                logger.warning(f"Error processing category {category}: {e}")
                continue
        
        # Cache results
        results.to_csv(cache_file)
        logger.info(f"Cached arXiv data to {cache_file}")
        
        return results

class DataIngestionPipeline:
    """Main data ingestion pipeline combining Trends and arXiv data."""
    
    def __init__(self, config):
        self.config = config
        self.trends_ingester = GoogleTrendsIngester(
            cache_dir=os.path.join(config.data_dir, "cache")
        )
        self.arxiv_ingester = ArxivIngester(
            cache_dir=os.path.join(config.data_dir, "cache")
        )
        self.github_ingester = GitHubAIIngester(
            cache_dir=os.path.join(config.data_dir, "cache")
        )
        self.funding_ingester = AIFundingIngester(
            cache_dir=os.path.join(config.data_dir, "cache")
        )
        self.jobs_ingester = AIJobsIngester(
            cache_dir=os.path.join(config.data_dir, "cache")
        )
        
    def ingest_all_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Ingest both Google Trends and arXiv data.
        
        Returns:
            Tuple of (trends_df, arxiv_df)
        """
        logger.info("Starting data ingestion pipeline")
        
        # Ingest Google Trends data
        trends_df = self.trends_ingester.get_trends_data(
            keywords=self.config.data.trends_keywords,
            timeframe=self.config.data.trends_timeframe,
            geo=self.config.data.trends_geo
        )
        
        # Ingest arXiv data
        arxiv_df = self.arxiv_ingester.get_arxiv_counts(
            categories=self.config.data.arxiv_categories,
            start_date=self.config.data.arxiv_start_date,
            end_date=self.config.data.arxiv_end_date
        )
        
        # Save raw data
        raw_data_dir = Path(self.config.data_dir) / "raw"
        raw_data_dir.mkdir(parents=True, exist_ok=True)
        
        trends_df.to_csv(raw_data_dir / "google_trends.csv")
        arxiv_df.to_csv(raw_data_dir / "arxiv_counts.csv")
        
        logger.info("Data ingestion completed")
        
        return trends_df, arxiv_df

    def ingest_all_data_extended(self) -> Dict[str, pd.DataFrame]:
        """
        Ingest all five proxy datasets:
        - Google Trends
        - arXiv submissions
        - GitHub AI repositories activity
        - AI funding (proxy)
        - AI jobs (proxy)
        """
        logger.info("Starting extended data ingestion pipeline (5 datasets)")

        raw_data: Dict[str, pd.DataFrame] = {}

        # Google Trends
        trends_df = self.trends_ingester.get_trends_data(
            keywords=self.config.data.trends_keywords,
            timeframe=self.config.data.trends_timeframe,
            geo=self.config.data.trends_geo,
            use_cache=True,
        )
        raw_data["trends"] = trends_df
        raw_data_dir = Path(self.config.data_dir) / "raw"
        raw_data_dir.mkdir(parents=True, exist_ok=True)
        trends_df.to_csv(raw_data_dir / "google_trends.csv")

        # arXiv
        arxiv_df = self.arxiv_ingester.get_arxiv_counts(
            categories=self.config.data.arxiv_categories,
            start_date=self.config.data.arxiv_start_date,
            end_date=self.config.data.arxiv_end_date,
            use_cache=True,
        )
        raw_data["arxiv"] = arxiv_df
        arxiv_df.to_csv(raw_data_dir / "arxiv_counts.csv")

        # GitHub
        github_df = self.github_ingester.get_github_data(
            topics=self.config.data.github_topics,
            timeframe=f"{self.config.data.github_start_date} {self.config.data.github_end_date}",
            use_cache=True,
        )
        raw_data["github"] = github_df
        github_df.to_csv(raw_data_dir / "github_ai_repositories.csv")

        # Funding (proxy; CSV optional)
        funding_csv_path = (
            self.config.data.funding_csv_path.strip()
            if getattr(self.config.data, "funding_csv_path", "") else ""
        )
        funding_csv_path = funding_csv_path if funding_csv_path else None
        funding_df = self.funding_ingester.get_funding_data(
            series_names=self.config.data.funding_series,
            start_date=self.config.data.funding_start_date,
            end_date=self.config.data.funding_end_date,
            use_cache=True,
            csv_path=funding_csv_path,
        )
        raw_data["funding"] = funding_df
        funding_df.to_csv(raw_data_dir / "ai_funding.csv")

        # Jobs (proxy; CSV optional)
        jobs_csv_path = (
            self.config.data.jobs_csv_path.strip()
            if getattr(self.config.data, "jobs_csv_path", "") else ""
        )
        jobs_csv_path = jobs_csv_path if jobs_csv_path else None
        jobs_df = self.jobs_ingester.get_jobs_data(
            series_names=self.config.data.jobs_series,
            start_date=self.config.data.jobs_start_date,
            end_date=self.config.data.jobs_end_date,
            use_cache=True,
            csv_path=jobs_csv_path,
        )
        raw_data["jobs"] = jobs_df
        jobs_df.to_csv(raw_data_dir / "ai_jobs.csv")

        logger.info("Extended ingestion pipeline completed")
        return raw_data
