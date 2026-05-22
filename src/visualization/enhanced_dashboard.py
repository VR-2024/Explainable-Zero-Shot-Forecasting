"""
Enhanced Interactive Dashboard with Real-time Updates

Features:
- Real-time WebSocket connection to API
- Live progress tracking
- Interactive visualizations
- Model comparison
- XAI insights
"""

import sys
from pathlib import Path
import json
import requests
from datetime import datetime
import asyncio

sys.path.append(str(Path(__file__).parent.parent.parent))

try:
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.s