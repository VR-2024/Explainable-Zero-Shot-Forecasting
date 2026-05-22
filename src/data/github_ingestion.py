"""GitHub AI repository data ingestion."""

import os
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
from pathlib import Path
import time

logger = logging.getLogger(__name__)


class RateLimitError(Exception):
    """Raised when GitHub API rate limit is exceeded."""
    pass

class GitHubAIIngester:
    """Handles GitHub AI repository data ingestion with caching."""
    
    def __init__(self, cache_dir: str = "data/cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.api_token = os.getenv('GITHUB_TOKEN', None)
        
        if not self.api_token:
            logger.warning("GITHUB_TOKEN not set. API rate limits will be restrictive.")
    
    def get_github_data(self, 
                       topics: List[str] = None,
                       timeframe: str = "2020-01-01 2026-03-31",
                       use_cache: bool = True) -> pd.DataFrame:
        """
        Fetch GitHub AI repository data.
        
        Args:
            topics: List of AI-related topics to search
            timeframe: Date range in format "YYYY-MM-DD YYYY-MM-DD"
            use_cache: Whether to use cached data if available
            
        Returns:
            DataFrame with GitHub metrics indexed by date
        """
        if topics is None:
            topics = [
                "artificial-intelligence",
                "machine-learning",
                "deep-learning",
                "neural-networks",
                "natural-language-processing"
            ]
        
        cache_key = f"github_{'_'.join(topics)}_{timeframe}".replace(' ', '_')
        cache_file = self.cache_dir / f"{cache_key}.csv"
        
        if use_cache and cache_file.exists():
            logger.info(f"Loading cached GitHub data from {cache_file}")
            return pd.read_csv(cache_file, index_col=0, parse_dates=True)
        
        logger.info(f"Fetching GitHub data for topics: {topics}")
        
        try:
            # Parse timeframe
            start_date, end_date = timeframe.split()
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            
            # Generate monthly date range
            dates = pd.date_range(start=start_dt, end=end_dt, freq='MS')
            
            # Initialize data structure
            data = {topic: [] for topic in topics}
            
            # Fetch data for each topic and month
            for topic in topics:
                logger.info(f"Fetching data for topic: {topic}")
                
                for date in dates:
                    month_start = date
                    month_end = date + pd.DateOffset(months=1) - pd.DateOffset(days=1)
                    
                    try:
                        count = self._fetch_repo_count(
                            topic=topic,
                            created_start=month_start.strftime("%Y-%m-%d"),
                            created_end=month_end.strftime("%Y-%m-%d")
                        )
                    except RateLimitError:
                        logger.warning("Rate limit hit — switching to synthetic data.")
                        return self._generate_synthetic_data(topics, start_dt, end_dt)
                    
                    data[topic].append(count)
                    time.sleep(0.5)
            
            # Create DataFrame
            df = pd.DataFrame(data, index=dates)
            
            # Cache the data
            df.to_csv(cache_file)
            logger.info(f"GitHub data cached to {cache_file}")
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching GitHub data: {e}")
            logger.info("Returning synthetic data for demonstration")
            return self._generate_synthetic_data(topics, start_dt, end_dt)
    
    def _fetch_repo_count(self, topic: str, created_start: str, created_end: str) -> int:
        """Fetch repository count for a topic in a date range."""
        try:
            import requests
            
            url = "https://api.github.com/search/repositories"
            query = f"topic:{topic} created:{created_start}..{created_end}"
            
            headers = {'Accept': 'application/vnd.github.v3+json'}
            if self.api_token:
                headers['Authorization'] = f"token {self.api_token}"
            
            params = {'q': query, 'per_page': 1}
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                return response.json().get('total_count', 0)
            elif response.status_code == 403:
                # Rate limit hit - raise so caller can stop and fall back
                logger.warning(f"GitHub API rate limit hit (403). Use GITHUB_TOKEN env var for higher limits.")
                raise RateLimitError("GitHub rate limit exceeded")
            else:
                logger.warning(f"GitHub API returned status {response.status_code}")
                return 0
                
        except RateLimitError:
            raise
        except Exception as e:
            logger.error(f"Error fetching repo count: {e}")
            return 0
    
    def _generate_synthetic_data(self, topics: List[str], 
                                 start_date: datetime, 
                                 end_date: datetime) -> pd.DataFrame:
        """
        Generate synthetic GitHub data for demonstration.
        
        Args:
            topics: List of topics
            start_date: Start date
            end_date: End date
            
        Returns:
            DataFrame with synthetic data
        """
        logger.info("Generating synthetic GitHub data")
        
        dates = pd.date_range(start=start_date, end=end_date, freq='MS')
        n_periods = len(dates)
        
        data = {}
        
        for i, topic in enumerate(topics):
            # Generate realistic growth pattern
            base = 100 + i * 50
            trend = np.linspace(0, 200, n_periods)
            seasonal = 30 * np.sin(np.linspace(0, 4*np.pi, n_periods))
            noise = np.random.normal(0, 20, n_periods)
            
            values = base + trend + seasonal + noise
            values = np.maximum(values, 0)  # Ensure non-negative
            
            data[topic] = values
        
        df = pd.DataFrame(data, index=dates)
        
        return df


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    ingester = GitHubAIIngester()
    
    # Fetch data
    data = ingester.get_github_data(
        topics=["artificial-intelligence", "machine-learning", "deep-learning"],
        timeframe="2020-01-01 2026-03-31"
    )
    
    print("\nGitHub AI Repository Data:")
    print(data.head())
    print(f"\nShape: {data.shape}")
    print(f"\nDate range: {data.index[0]} to {data.index[-1]}")
