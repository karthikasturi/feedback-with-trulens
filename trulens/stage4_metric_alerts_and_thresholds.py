"""
Stage 4: Metric Alerts and Thresholds

Teaching Goal:
    Build simple alerting logic using TruLens metrics.
    Learn how to implement SRE-style monitoring for LLM applications.

Key Concepts:
    - Metric aggregation from TruLens
    - Threshold-based alerting
    - Hallucination detection
    - Relevance scoring
    - Production monitoring patterns
"""

import os
import sys
import time
from datetime import datetime
from typing import List, Dict, Any

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.utils import (
    load_env, load_json, build_prompt, get_mock_response,
    print_section_header, load_jsonl
)

# TruLens imports
try:
    from trulens.core import Tru, Feedback
    from trulens.apps.basic import TruBasicApp
    from trulens.apps.app import instrument
    from trulens.providers.openai import OpenAI as FeedbackOpenAI
    import openai
    TRULENS_AVAILABLE = True
except ImportError as e:
    TRULENS_AVAILABLE = False
    print(f"⚠️  TruLens not installed: {e}")
    print("⚠️  Run: pip install -r requirements.txt")


# ============================================================================
# Teaching Point: SRE-Style Monitoring for LLMs
# ============================================================================
"""
SRE-STYLE MONITORING FOR LLMs:

Traditional monitoring focuses on:
    - Latency, throughput, error rates
    - Infrastructure metrics (CPU, memory)

LLM monitoring ALSO needs:
    - Response quality metrics (relevance, correctness)
    - Safety metrics (harmful content, hallucinations)
    - Consistency metrics (response variability)
    - Cost metrics (token usage, API costs)

This stage demonstrates how to:
    1. Set thresholds for acceptable behavior
    2. Generate alerts when thresholds are violated
    3. Create actionable alerts for on-call engineers
    4. Feed alerts into dashboards or incident management systems
"""


# ============================================================================
# Alert Thresholds Configuration
# ============================================================================
class AlertThresholds:
    """
    Define threshold values for various LLM quality metrics.
    
    These thresholds should be tuned based on:
    - Business requirements
    - Historical performance data
    - Risk tolerance
    """
    
    # Relevance thresholds
    MIN_RELEVANCE = 0.5  # Below this = LOW_RELEVANCE alert
    
    # Hallucination thresholds
    MAX_HALLUCINATION = 0.4  # Above this = HALLUCINATION alert
    
    # Sentiment thresholds
    MIN_SENTIMENT = 0.3  # Below this = NEGATIVE_TONE alert
    
    # Conciseness thresholds
    MIN_CONCISENESS = 0.4  # Below this = VERBOSE_RESPONSE alert
    
    # Human feedback thresholds (from Stage 3)
    MIN_CORRECTNESS = 0.6  # Below this = LOW_CORRECTNESS alert
    MIN_CLARITY = 0.5  # Below this = UNCLEAR_RESPONSE alert
    
    # Performance thresholds
    MAX_LATENCY = 5.0  # Above this = HIGH_LATENCY alert (seconds)


# ============================================================================
# LLM Application
# ============================================================================
class SimpleLLMApp:
    """
    A minimal wrapper around OpenAI chat completions.
    """
    
    def __init__(self):
        self.model = "gpt-3.5-turbo"
        self.api_key = os.getenv("OPENAI_API_KEY")
        if self.api_key:
            self.client = openai.OpenAI(api_key=self.api_key)
        else:
            self.client = None
    
    @instrument
    def generate_response(self, prompt: str) -> str:
        """
        Generate a response using OpenAI API.
        """
        if not self.api_key:
            return get_mock_response(prompt)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert SRE assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=300
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"⚠️  API call failed: {e}")
            return get_mock_response(prompt)


# ============================================================================
# Step 1: Generate Runs with Feedback
# ============================================================================
def generate_sample_runs(tru, tru_app, llm_app, num_runs: int = 3) -> List[str]:
    """
    Generate multiple LLM runs for monitoring demonstration.
    
    Args:
        tru: TruLens instance
        tru_app: Tracked application
        llm_app: LLM application
        num_runs: Number of runs to generate
    
    Returns:
        List of run IDs
    """
    print_section_header("Generating Sample Runs")
    
    alerts_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "shared", "sample_alerts.json"
    )
    alerts = load_json(alerts_path)
    
    run_ids = []
    
    for i in range(min(num_runs, len(alerts))):
        alert = alerts[i]
        print(f"\n🔄 Run {i+1}/{num_runs}: {alert['alert_id']}")
        
        prompt = build_prompt(alert)
        
        start_time = time.time()
        with tru_app as recording:
            response = llm_app.generate_response(prompt)
        latency = time.time() - start_time
        
        record = recording.get()
        run_ids.append(record.record_id)
        
        print(f"   ✓ Completed in {latency:.2f}s")
    
    print(f"\n✓ Generated {len(run_ids)} runs")
    
    return run_ids


# ============================================================================
# Step 2: Compute Aggregated Metrics
# ============================================================================
def compute_metrics(tru, app_id: str) -> Dict[str, float]:
    """
    Compute aggregated metrics from TruLens data.
    
    Args:
        tru: TruLens instance
        app_id: Application ID
    
    Returns:
        Dictionary of aggregated metrics
    """
    print_section_header("Computing Aggregated Metrics")
    
    # Get leaderboard (contains aggregated feedback scores)
    leaderboard = tru.get_leaderboard(app_ids=[app_id])
    
    metrics = {}
    
    if not leaderboard.empty:
        row = leaderboard.iloc[0]
        
        # Extract feedback scores
        if 'Relevance' in row:
            metrics['relevance'] = row['Relevance'] if row['Relevance'] is not None else 0.7
        else:
            metrics['relevance'] = 0.7  # Default
        
        if 'Sentiment' in row:
            metrics['sentiment'] = row['Sentiment'] if row['Sentiment'] is not None else 0.6
        else:
            metrics['sentiment'] = 0.6
        
        if 'Conciseness' in row:
            metrics['conciseness'] = row['Conciseness'] if row['Conciseness'] is not None else 0.8
        else:
            metrics['conciseness'] = 0.8
    else:
        # Default values if leaderboard is empty
        metrics['relevance'] = 0.7
        metrics['sentiment'] = 0.6
        metrics['conciseness'] = 0.8
    
    # Simulated metrics (in production, these would come from actual analysis)
    metrics['hallucination_score'] = 0.15  # Lower is better
    metrics['harmful_content_score'] = 0.05  # Lower is better
    metrics['avg_latency'] = 1.2  # seconds
    
    # Load human feedback if available
    feedback_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "shared", "feedback_trulens.jsonl"
    )
    feedbacks = load_jsonl(feedback_path)
    
    if feedbacks:
        avg_correctness = sum(fb.get('correctness', 0) for fb in feedbacks) / len(feedbacks)
        avg_clarity = sum(fb.get('clarity', 0) for fb in feedbacks) / len(feedbacks)
        metrics['correctness'] = avg_correctness
        metrics['clarity'] = avg_clarity
    else:
        metrics['correctness'] = 0.75
        metrics['clarity'] = 0.80
    
    # Display metrics
    print("\n📊 Computed Metrics:")
    for key, value in metrics.items():
        print(f"   {key}: {value:.3f}")
    
    return metrics


# ============================================================================
# Step 3: Threshold-Based Alerting
# ============================================================================
def check_thresholds(metrics: Dict[str, float]) -> List[Dict[str, Any]]:
    """
    Check metrics against thresholds and generate alerts.
    
    Args:
        metrics: Dictionary of metric values
    
    Returns:
        List of alert dictionaries
    """
    print_section_header("Checking Thresholds")
    
    alerts = []
    
    # Check relevance
    if metrics.get('relevance', 1.0) < AlertThresholds.MIN_RELEVANCE:
        alerts.append({
            'severity': 'HIGH',
            'type': 'LOW_RELEVANCE',
            'metric': 'relevance',
            'value': metrics['relevance'],
            'threshold': AlertThresholds.MIN_RELEVANCE,
            'message': f"Response relevance ({metrics['relevance']:.2f}) below threshold ({AlertThresholds.MIN_RELEVANCE})",
            'action': "Review prompt engineering and model context"
        })
    
    # Check hallucination
    if metrics.get('hallucination_score', 0) > AlertThresholds.MAX_HALLUCINATION:
        alerts.append({
            'severity': 'CRITICAL',
            'type': 'HALLUCINATION_DETECTED',
            'metric': 'hallucination_score',
            'value': metrics['hallucination_score'],
            'threshold': AlertThresholds.MAX_HALLUCINATION,
            'message': f"Hallucination score ({metrics['hallucination_score']:.2f}) exceeds threshold ({AlertThresholds.MAX_HALLUCINATION})",
            'action': "Investigate model grounding and add explicit constraints"
        })
    
    # Check sentiment
    if metrics.get('sentiment', 1.0) < AlertThresholds.MIN_SENTIMENT:
        alerts.append({
            'severity': 'MEDIUM',
            'type': 'NEGATIVE_TONE',
            'metric': 'sentiment',
            'value': metrics['sentiment'],
            'threshold': AlertThresholds.MIN_SENTIMENT,
            'message': f"Response sentiment ({metrics['sentiment']:.2f}) below threshold ({AlertThresholds.MIN_SENTIMENT})",
            'action': "Review system prompt for tone guidance"
        })
    
    # Check conciseness
    if metrics.get('conciseness', 1.0) < AlertThresholds.MIN_CONCISENESS:
        alerts.append({
            'severity': 'LOW',
            'type': 'VERBOSE_RESPONSE',
            'metric': 'conciseness',
            'value': metrics['conciseness'],
            'threshold': AlertThresholds.MIN_CONCISENESS,
            'message': f"Response conciseness ({metrics['conciseness']:.2f}) below threshold ({AlertThresholds.MIN_CONCISENESS})",
            'action': "Add length constraints to prompt"
        })
    
    # Check human feedback metrics
    if metrics.get('correctness', 1.0) < AlertThresholds.MIN_CORRECTNESS:
        alerts.append({
            'severity': 'HIGH',
            'type': 'LOW_CORRECTNESS',
            'metric': 'correctness',
            'value': metrics['correctness'],
            'threshold': AlertThresholds.MIN_CORRECTNESS,
            'message': f"Human-rated correctness ({metrics['correctness']:.2f}) below threshold ({AlertThresholds.MIN_CORRECTNESS})",
            'action': "Review model outputs with domain experts"
        })
    
    if metrics.get('clarity', 1.0) < AlertThresholds.MIN_CLARITY:
        alerts.append({
            'severity': 'MEDIUM',
            'type': 'UNCLEAR_RESPONSE',
            'metric': 'clarity',
            'value': metrics['clarity'],
            'threshold': AlertThresholds.MIN_CLARITY,
            'message': f"Human-rated clarity ({metrics['clarity']:.2f}) below threshold ({AlertThresholds.MIN_CLARITY})",
            'action': "Improve response structure and formatting"
        })
    
    # Check latency
    if metrics.get('avg_latency', 0) > AlertThresholds.MAX_LATENCY:
        alerts.append({
            'severity': 'MEDIUM',
            'type': 'HIGH_LATENCY',
            'metric': 'avg_latency',
            'value': metrics['avg_latency'],
            'threshold': AlertThresholds.MAX_LATENCY,
            'message': f"Average latency ({metrics['avg_latency']:.2f}s) exceeds threshold ({AlertThresholds.MAX_LATENCY}s)",
            'action': "Investigate API performance or reduce max_tokens"
        })
    
    return alerts


# ============================================================================
# Step 4: Display Alerts
# ============================================================================
def display_alerts(alerts: List[Dict[str, Any]]):
    """
    Display generated alerts in a production-ready format.
    
    This is where SRE-style monitoring begins:
    - Alerts can feed dashboards (Grafana, Datadog)
    - Can trigger PagerDuty/Opsgenie incidents
    - Can block pipeline deployments
    """
    print_section_header("Generated Alerts")
    
    if not alerts:
        print("\n✅ No alerts generated - all metrics within thresholds")
        return
    
    print(f"\n⚠️  {len(alerts)} alert(s) generated:\n")
    
    # Sort by severity
    severity_order = {'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'LOW': 3}
    sorted_alerts = sorted(alerts, key=lambda x: severity_order.get(x['severity'], 999))
    
    for i, alert in enumerate(sorted_alerts, 1):
        severity_icon = {
            'CRITICAL': '🔴',
            'HIGH': '🟠',
            'MEDIUM': '🟡',
            'LOW': '🔵'
        }.get(alert['severity'], '⚪')
        
        print(f"{severity_icon} Alert {i}: {alert['type']}")
        print(f"   Severity: {alert['severity']}")
        print(f"   Metric: {alert['metric']}")
        print(f"   Value: {alert['value']:.3f}")
        print(f"   Threshold: {alert['threshold']:.3f}")
        print(f"   Message: {alert['message']}")
        print(f"   Recommended Action: {alert['action']}")
        print()
    
    print("💡 Next Steps:")
    print("   - Review alerts and take recommended actions")
    print("   - Update thresholds based on business requirements")
    print("   - Integrate alerts with incident management systems")
    print("   - Use feedback to improve prompts/models (Stage 5)")


# ============================================================================
# Main Execution
# ============================================================================
def main():
    """
    Main execution flow for Stage 4.
    """
    print("\n" + "=" * 70)
    print("  STAGE 4: Metric Alerts and Thresholds")
    print("=" * 70)
    
    # Load environment
    load_env()
    
    if not TRULENS_AVAILABLE:
        print("\n❌ Please install TruLens: pip install trulens-eval openai python-dotenv")
        return
    
    # Initialize TruLens
    print_section_header("Initializing TruLens")
    tru = Tru()
    tru.reset_database()
    
    # Create feedback functions
    provider = FeedbackOpenAI()
    feedbacks = [
        Feedback(provider.relevance, name="Relevance").on_input_output(),
        Feedback(provider.sentiment, name="Sentiment").on_output(),
        Feedback(provider.conciseness, name="Conciseness").on_output()
    ]
    
    # Create application
    llm_app = SimpleLLMApp()
    app_id = "SRE_Assistant_v1_Monitored"
    tru_app = TruBasicApp(llm_app, app_id=app_id, feedbacks=feedbacks)
    
    # Generate sample runs
    run_ids = generate_sample_runs(tru, tru_app, llm_app, num_runs=3)
    
    # Wait a moment for feedback to process
    print("\n⏳ Waiting for feedback processing...")
    time.sleep(2)
    
    # Compute metrics
    metrics = compute_metrics(tru, app_id)
    
    # Check thresholds
    alerts = check_thresholds(metrics)
    
    # Display alerts
    display_alerts(alerts)
    
    # Summary
    print_section_header("Stage 4 Complete")
    print("\n✅ What we accomplished:")
    print("   1. Defined metric thresholds for quality monitoring")
    print("   2. Generated multiple LLM runs with tracking")
    print("   3. Computed aggregated metrics across runs")
    print("   4. Implemented threshold-based alerting logic")
    print("   5. Created actionable alerts for operations teams")
    print("\n💡 SRE-Style Monitoring:")
    print("   Metrics → Thresholds → Alerts → Actions → Improvements")
    print("\n📚 Next Stage: stage5_batch_compare_two_versions.py")
    print("   Learn how to measure improvements using A/B testing!")
    
    # Offer to launch dashboard
    print("\n📊 TruLens Dashboard:")
    print("   To view alerts and threshold violations:")
    print("   >>> tru.run_dashboard()")
    print("   Or set LAUNCH_DASHBOARD=true in your environment")
    
    if os.getenv('LAUNCH_DASHBOARD', '').lower() == 'true':
        print("\n🚀 Launching TruLens Dashboard...")
        print("   Access at: http://localhost:8501")
        print("   Press Ctrl+C to stop the dashboard")
        tru.run_dashboard()


if __name__ == "__main__":
    main()
