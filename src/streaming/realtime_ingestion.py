"""
Real-time data streaming for AI adoption forecasting.

Provides continuous data ingestion from Google Trends and arXiv
with automatic pipeline triggering and alert generation.
"""

import asyncio
import logging
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
from pathlib import Path
import pandas as pd
import numpy as np

# Async HTTP client
import aiohttp

# WebSocket support
import websockets

# Scheduling
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

# Import our data ingestion
import sys
sys.path.append(str(Path(__file__).parent.parent))
from data.ingestion import GoogleTrendsIngester, ArxivIngester
from config import Config

logger = logging.getLogger(__name__)

class RealTimeDataStreamer:
    """Real-time data streaming and monitoring system."""
    
    def __init__(self, config: Config):
        self.config = config
        self.trends_ingester = GoogleTrendsIngester()
        self.arxiv_ingester = ArxivIngester()
        self.scheduler = AsyncIOScheduler()
        
        # WebSocket connections for real-time updates
        self.websocket_clien