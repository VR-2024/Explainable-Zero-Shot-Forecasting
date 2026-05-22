"""
NVIDIA Llama-3.3-Nemotron-Super-49B-v1.5 Agent Client
Handles natural language queries and converts them to API calls
"""

from openai import OpenAI
import json
import requests
from typing import Dict, Any, List, Optional
from .tools import FORECAST_TOOLS


class NemotronAgent:
    """
    AI Agent powered by NVIDIA Llama-3.3-Nemotron-Super-49B-v1.5
    Handles natural language queries and converts them to API calls
    """
    
    def __init__(
        self,
        nemotron_url: str = "http://localhost:5000/v1",
        backend_api_url: str = "http://localhost:8000",
        api_key: str = "dummy"
    ):
        """
        Initialize the Nemotron Agent
        
        Args:
            nemotron_url: URL of the vLLM server running Nemotron
            backend_api_url: URL of your FastAPI backend
            api_key: API key (vLLM doesn't require real key)
        """
        self.client = OpenAI(
            base_url=nemotron_url,
            api_key=api_key
        )
        self.backend_api = backend_api_url
        self.conversation_history = []
        self.model_name = "Llama-3_3-Nemotron-Super-49B-v1_5"
        
    def chat(
        self,
        user_message: str,
        reasoning_mode: bool = True,
        temperature: float = 0.6,
        top_p: float = 0.95,
        max_tokens: int = 32768
    ) -> Dict[str, Any]:
        """
        Process user message and execute appropriate actions
        
        Args:
            user_message: Natural language query from user
            reasoning_mode: Enable deep reasoning (True) or fast mode (False)
            temperature: Sampling temperature (0.6 for reasoning, 0.0 for fast)
            top_p: Top-p sampling (0.95 recommended)
            max_tokens: Maximum tokens in response
            
        Returns:
            Dict containing:
                - response: Final text response
                - reasoning: Extracted reasoning (if available)
                - tool_calls: List of tool calls made (if any)
                - success: Boolean indicating success
        """
        
        try:
            # Set system prompt based on reasoning mode
            system_prompt = "" if reasoning_mode else "/no_think"
            
            # Adjust temperature for fast mode
            if not reasoning_mode:
                temperature = 0.0  # Greedy decoding for fast mode
            
            # Add user message to history
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            
            # Call Nemotron with tool definitions
            completion = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    *self.conversation_history
                ],
                tools=FORECAST_TOOLS,
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
                stream=False
            )
            
            response_message = completion.choices[0].message
            
            # Check if model wants to call tools
            if response_message.tool_calls:
                return self._handle_tool_calls(response_message, temperature, top_p, max_tokens)
            else:
                # Direct response without tool calls
                self.conversation_history.append({
                    "role": "assistant",
                    "content": response_message.content
                })
                
                return {
                    "response": response_message.content,
                    "reasoning": self._extract_reasoning(response_message.content),
                    "tool_calls": None,
                    "success": True
                }
                
        except Exception as e:
            return {
                "response": f"Error: {str(e)}",
                "reasoning": None,
                "tool_calls": None,
                "success": False,
                "error": str(e)
            }
    
    def _handle_tool_calls(
        self,
        message,
        temperature: float,
        top_p: float,
        max_tokens: int
    ) -> Dict[str, Any]:
        """Execute tool calls and generate final response"""
        
        tool_results = []
        reasoning = self._extract_reasoning(message.content) if message.content else ""
        
        # Add assistant message with tool calls to history
        self.conversation_history.append({
            "role": "assistant",
            "content": message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in message.tool_calls
            ]
        })
        
        # Execute each tool call
        for tool_call in message.tool_calls:
            function_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)
            
            print(f"🔧 Calling tool: {function_name}")
            print(f"📋 Arguments: {json.dumps(arguments, indent=2)}")
            
            # Execute the tool
            result = self._execute_tool(function_name, arguments)
            tool_results.append({
                "tool": function_name,
                "arguments": arguments,
                "result": result
            })
            
            # Add tool result to conversation
            self.conversation_history.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })
        
        # Get final response from model after tool execution
        try:
            final_completion = self.client.chat.completions.create(
                model=self.model_name,
                messages=self.conversation_history,
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
                stream=False
            )
            
            final_response = final_completion.choices[0].message.content
            
            self.conversation_history.append({
                "role": "assistant",
                "content": final_response
            })
            
            return {
                "response": final_response,
                "reasoning": reasoning,
                "tool_calls": tool_results,
                "success": True
            }
            
        except Exception as e:
            return {
                "response": f"Tool execution completed but error generating response: {str(e)}",
                "reasoning": reasoning,
                "tool_calls": tool_results,
                "success": False,
                "error": str(e)
            }
    
    def _execute_tool(self, function_name: str, arguments: Dict) -> Dict:
        """Execute API calls to your FastAPI backend"""
        
        try:
            if function_name == "run_forecast":
                # POST /forecast
                response = requests.post(
                    f"{self.backend_api}/forecast",
                    json=arguments,
                    timeout=120
                )
                response.raise_for_status()
                return response.json()
            
            elif function_name == "get_forecast_status":
                # GET /forecast/{job_id}/status
                response = requests.get(
                    f"{self.backend_api}/forecast/{arguments['job_id']}/status",
                    timeout=30
                )
                response.raise_for_status()
                return response.json()
            
            elif function_name == "get_forecast_results":
                # GET /forecast/{job_id}/results
                response = requests.get(
                    f"{self.backend_api}/forecast/{arguments['job_id']}/results",
                    timeout=30
                )
                response.raise_for_status()
                return response.json()
            
            elif function_name == "get_forecast_series":
                # GET /forecast/{job_id}/series/{keyword}
                response = requests.get(
                    f"{self.backend_api}/forecast/{arguments['job_id']}/series/{arguments['keyword']}",
                    timeout=30
                )
                response.raise_for_status()
                return response.json()
            
            elif function_name == "explain_forecast":
                # Get XAI explanations from results
                response = requests.get(
                    f"{self.backend_api}/forecast/{arguments['job_id']}/results",
                    timeout=30
                )
                response.raise_for_status()
                results = response.json()
                
                # Extract XAI data from stage6
                xai_data = results.get("stage6", {})
                return {
                    "xai_layers": xai_data.get("xai_layers", 0),
                    "attention_maps": xai_data.get("attention_maps", 0),
                    "shap_analyses": xai_data.get("shap_analyses", 0),
                    "event_narratives": xai_data.get("event_narratives", 0),
                    "keyword": arguments['keyword']
                }
            
            elif function_name == "compare_models":
                # Extract model comparison from results
                response = requests.get(
                    f"{self.backend_api}/forecast/{arguments['job_id']}/results",
                    timeout=30
                )
                response.raise_for_status()
                results = response.json()
                
                stage7 = results.get("stage7", {})
                return {
                    "models_compared": stage7.get("models_compared", []),
                    "performance_summary": stage7.get("performance_summary", {}),
                    "best_model": stage7.get("best_model", ""),
                    "improvement": self._calculate_improvement(stage7.get("performance_summary", {}))
                }
            
            elif function_name == "get_historical_data":
                # Get historical data from results
                response = requests.get(
                    f"{self.backend_api}/forecast/{arguments['job_id']}/historical",
                    timeout=30
                )
                response.raise_for_status()
                return response.json()
            
            else:
                return {"error": f"Unknown function: {function_name}"}
                
        except requests.exceptions.RequestException as e:
            return {
                "error": f"API request failed: {str(e)}",
                "function": function_name,
                "arguments": arguments
            }
        except Exception as e:
            return {
                "error": f"Tool execution error: {str(e)}",
                "function": function_name,
                "arguments": arguments
            }
    
    def _extract_reasoning(self, content: str) -> Optional[str]:
        """Extract reasoning from <think> tags"""
        if not content:
            return None
            
        if "<think>" in content and "</think>" in content:
            start = content.find("<think>") + 7
            end = content.find("</think>")
            return content[start:end].strip()
        return None
    
    def _calculate_improvement(self, performance: Dict[str, float]) -> Dict[str, float]:
        """Calculate improvement percentages vs baseline"""
        if not performance or "ARIMA" not in performance:
            return {}
        
        baseline_mae = performance["ARIMA"]
        improvements = {}
        
        for model, mae in performance.items():
            if model != "ARIMA":
                improvement = ((baseline_mae - mae) / baseline_mae) * 100
                improvements[model] = round(improvement, 2)
        
        return improvements
    
    def reset_conversation(self):
        """Clear conversation history"""
        self.conversation_history = []
        print("🔄 Conversation history cleared")
    
    def get_conversation_history(self) -> List[Dict]:
        """Get current conversation history"""
        return self.conversation_history.copy()


# Example usage and testing
if __name__ == "__main__":
    import sys
    
    # Initialize agent
    agent = NemotronAgent(
        nemotron_url="http://localhost:5000/v1",
        backend_api_url="http://localhost:8000"
    )
    
    # Example queries
    test_queries = [
        "Forecast AI adoption for ChatGPT over the next 6 months",
        "Show me the trend of Generative AI from 2023 to now",
        "Explain why the ChatGPT prediction increased",
        "Compare Chronos model vs ARIMA for accuracy",
        "What's the best model for forecasting AI trends?"
    ]
    
    print("="*80)
    print("NEMOTRON AGENT TEST")
    print("="*80)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'='*80}")
        print(f"Test {i}/{len(test_queries)}")
        print(f"{'='*80}")
        print(f"User: {query}")
        print(f"{'='*80}")
        
        result = agent.chat(query, reasoning_mode=True)
        
        if result["reasoning"]:
            print(f"\n🧠 Reasoning:")
            print(f"{result['reasoning'][:500]}...")  # First 500 chars
        
        if result["tool_calls"]:
            print(f"\n🔧 Tool Calls:")
            for call in result["tool_calls"]:
                print(f"  - {call['tool']}")
                print(f"    Args: {json.dumps(call['arguments'], indent=6)}")
        
        print(f"\n💬 Response:")
        print(f"{result['response']}")
        
        if not result["success"]:
            print(f"\n❌ Error: {result.get('error', 'Unknown error')}")
        
        # Reset for next query
        agent.reset_conversation()
    
    print(f"\n{'='*80}")
    print("TEST COMPLETE")
    print(f"{'='*80}")
