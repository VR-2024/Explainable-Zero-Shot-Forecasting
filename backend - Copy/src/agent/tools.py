"""
Tool definitions for Nemotron Agent
Defines all available functions the agent can call
"""

FORECAST_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "run_forecast",
            "description": "Run AI adoption forecast for specified keywords and time horizon. Returns a job_id to track progress.",
            "parameters": {
                "type": "object",
                "properties": {
                    "keywords": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Keywords to forecast (e.g., ['ChatGPT', 'Generative AI', 'artificial intelligence'])"
                    },
                    "horizons": {
                        "type": "array",
                        "items": {"type": "integer"},
                        "description": "Forecast horizons in months. Choose from [3, 6, 12]"
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Start date for historical data in YYYY-MM-DD format (e.g., '2020-01-01')"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End date for historical data in YYYY-MM-DD format (e.g., '2024-12-31')"
                    },
                    "arxiv_categories": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional arXiv categories for academic data (e.g., ['cs.AI', 'cs.LG', 'cs.CL'])"
                    }
                },
                "required": ["keywords", "horizons", "start_date", "end_date"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_forecast_status",
            "description": "Check the status and progress of a running forecast job",
            "parameters": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The job ID returned from run_forecast"
                    }
                },
                "required": ["job_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_forecast_results",
            "description": "Get the complete results of a finished forecast including all 7 pipeline stages",
            "parameters": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The job ID of the completed forecast"
                    }
                },
                "required": ["job_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_forecast_series",
            "description": "Get detailed time series data for a specific keyword including historical and predicted values",
            "parameters": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The job ID of the forecast"
                    },
                    "keyword": {
                        "type": "string",
                        "description": "The specific keyword to get series data for"
                    }
                },
                "required": ["job_id", "keyword"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "explain_forecast",
            "description": "Get XAI (Explainable AI) explanations including attention maps, SHAP values, and event attributions",
            "parameters": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The job ID of the forecast to explain"
                    },
                    "keyword": {
                        "type": "string",
                        "description": "The specific keyword to explain"
                    }
                },
                "required": ["job_id", "keyword"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_models",
            "description": "Compare performance of different forecasting models (ARIMA, XGBoost, Chronos, etc.)",
            "parameters": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The job ID containing model comparison data"
                    }
                },
                "required": ["job_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_historical_data",
            "description": "Get historical data for specified keywords from Google Trends, arXiv, GitHub, etc.",
            "parameters": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The job ID to get historical data from"
                    }
                },
                "required": ["job_id"]
            }
        }
    }
]
