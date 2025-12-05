"""
Shared utilities for TruLens LLM monitoring and feedback loop demonstration.
"""
import os
import json
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv


def load_env() -> None:
    """
    Load environment variables from .env file.
    Raises a warning if OPENAI_API_KEY is not set.
    """
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("⚠️  WARNING: OPENAI_API_KEY not found in environment.")
        print("   The scripts will use mock responses as fallback.")
    else:
        print("✓ OPENAI_API_KEY loaded successfully.")


def save_jsonl(path: str, record: Dict[str, Any]) -> None:
    """
    Append a JSON record to a JSONL file.
    
    Args:
        path: Path to the JSONL file
        record: Dictionary to append as a JSON line
    """
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    print(f"✓ Record saved to {path}")


def load_jsonl(path: str) -> List[Dict[str, Any]]:
    """
    Load all records from a JSONL file.
    
    Args:
        path: Path to the JSONL file
    
    Returns:
        List of dictionaries
    """
    if not os.path.exists(path):
        return []
    
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def load_json(path: str) -> Any:
    """
    Load data from a JSON file.
    
    Args:
        path: Path to the JSON file
    
    Returns:
        Parsed JSON data
    """
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_prompt(alert: Dict[str, Any], context: Optional[str] = None) -> str:
    """
    Build a prompt for the LLM based on an alert incident.
    
    Args:
        alert: Dictionary containing alert information
        context: Optional additional context to include
    
    Returns:
        Formatted prompt string
    """
    prompt = f"""You are an expert SRE assistant. Analyze the following incident alert:

Alert ID: {alert.get('alert_id', 'N/A')}
Description: {alert.get('description', 'N/A')}
Suspected Cause: {alert.get('suspected_cause', 'N/A')}
Cluster: {alert.get('cluster', 'N/A')}
Severity: {alert.get('severity', 'N/A')}
"""
    
    if context:
        prompt += f"\nAdditional Context: {context}\n"
    
    prompt += "\nProvide a detailed analysis and recommended actions to resolve this incident."
    
    return prompt


def get_mock_response(prompt: str) -> str:
    """
    Generate a deterministic mock response when API key is not available.
    
    Args:
        prompt: The input prompt
    
    Returns:
        Mock response string
    """
    # Simple deterministic response based on prompt length
    response_id = len(prompt) % 3
    
    responses = [
        "This appears to be a memory leak issue. Recommended actions: 1) Check application logs for out-of-memory errors. 2) Review recent code deployments. 3) Increase heap size temporarily. 4) Enable garbage collection logging for analysis.",
        "Network latency spike detected. Recommended actions: 1) Verify network connectivity between services. 2) Check for DNS resolution issues. 3) Review load balancer health. 4) Analyze packet loss metrics.",
        "Database connection pool exhaustion. Recommended actions: 1) Increase connection pool size. 2) Check for long-running queries. 3) Review application connection handling. 4) Monitor for connection leaks."
    ]
    
    return responses[response_id]


def print_section_header(title: str) -> None:
    """
    Print a formatted section header.
    
    Args:
        title: Section title
    """
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_metrics(metrics: Dict[str, Any], indent: int = 0) -> None:
    """
    Pretty print metrics dictionary.
    
    Args:
        metrics: Dictionary of metrics to print
        indent: Indentation level
    """
    indent_str = " " * indent
    for key, value in metrics.items():
        if isinstance(value, dict):
            print(f"{indent_str}{key}:")
            print_metrics(value, indent + 2)
        else:
            print(f"{indent_str}{key}: {value}")
