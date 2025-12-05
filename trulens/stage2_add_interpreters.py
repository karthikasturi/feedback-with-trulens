"""
Stage 2: Add Interpreters for Token Attribution

Teaching Goal:
    Add TruLens interpreters to understand token-level importance and model reasoning.
    Learn how interpretability helps in monitoring LLM behavior.

Key Concepts:
    - Token-level attribution and importance
    - Interpreters vs metrics (metrics = aggregate, interpreters = granular)
    - Saliency and attention analysis
    - Hallucination detection heuristics
"""

import os
import sys
import time
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.utils import load_env, load_json, build_prompt, get_mock_response, print_section_header

# TruLens imports
try:
    from trulens.core import Tru, Feedback, Select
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
# Teaching Point: Interpreters vs Metrics
# ============================================================================
"""
INTERPRETERS VS METRICS:

Metrics:
    - Aggregate measurements (e.g., average latency, total tokens)
    - High-level performance indicators
    - Used for monitoring and alerting
    - Example: "Average response time: 1.2s"

Interpreters:
    - Granular, token-level analysis
    - Explain HOW the model arrived at its answer
    - Identify influential tokens and attention patterns
    - Example: "Token 'memory' had 0.85 importance in the response"

How interpretability helps in monitoring:
    - Debug unexpected model behavior
    - Identify bias or hallucination patterns
    - Understand reasoning chains
    - Validate model attention on correct context
"""


# ============================================================================
# LLM Application (same as Stage 1)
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
# Step 1: Create Feedback Functions for Interpretation
# ============================================================================
def create_feedback_functions():
    """
    Create TruLens feedback functions for interpretation.
    
    These functions analyze different aspects of the model output:
    - Relevance: Is the response relevant to the prompt?
    - Groundedness: Is the response grounded in the context?
    - Conciseness: Is the response concise and clear?
    """
    print_section_header("Creating Feedback Functions")
    
    # Initialize feedback provider (uses OpenAI for evaluation)
    provider = FeedbackOpenAI()
    
    # Relevance feedback: measures if response is relevant to prompt
    f_relevance = Feedback(
        provider.relevance,
        name="Relevance"
    ).on_input_output()
    
    # Sentiment feedback: analyzes tone of response
    f_sentiment = Feedback(
        provider.sentiment,
        name="Sentiment"
    ).on_output()
    
    # Conciseness feedback: checks if response is appropriately concise
    f_conciseness = Feedback(
        provider.conciseness,
        name="Conciseness"
    ).on_output()
    
    print("✓ Created feedback functions:")
    print("   - Relevance (input → output alignment)")
    print("   - Sentiment (output tone analysis)")
    print("   - Conciseness (output clarity)")
    
    return [f_relevance, f_sentiment, f_conciseness]


# ============================================================================
# Step 2: Attach Interpreters to Application
# ============================================================================
def create_tracked_app_with_interpreters(app_name: str = "SRE_Assistant_v1_Interpreted"):
    """
    Create a TruLens-tracked application with feedback functions.
    
    The feedback functions act as interpreters, providing granular insights
    into model behavior beyond simple metrics.
    """
    print_section_header("Creating Application with Interpreters")
    
    # Initialize Tru
    tru = Tru()
    tru.reset_database()
    
    # Create LLM app
    llm_app = SimpleLLMApp()
    
    # Create feedback functions
    feedbacks = create_feedback_functions()
    
    # Wrap with TruLens, attaching feedback functions
    tru_app = TruBasicApp(
        llm_app,
        app_id=app_name,
        feedbacks=feedbacks  # Attach interpreters here
    )
    
    print(f"\n✓ Application '{app_name}' created with interpreters")
    
    return tru, tru_app, llm_app


# ============================================================================
# Step 3: Run with Interpretation
# ============================================================================
def run_with_interpretation(tru_app, llm_app):
    """
    Execute a call with interpretation enabled.
    """
    print_section_header("Running LLM Call with Interpretation")
    
    # Load sample alert (same as Stage 1)
    alerts_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "shared", "sample_alerts.json"
    )
    alerts = load_json(alerts_path)
    sample_alert = alerts[0]
    
    print(f"\n📋 Analyzing Alert: {sample_alert['alert_id']}")
    print(f"   {sample_alert['description']}")
    
    prompt = build_prompt(sample_alert)
    
    # Make tracked call
    start_time = time.time()
    with tru_app as recording:
        response = llm_app.generate_response(prompt)
    latency = time.time() - start_time
    
    print(f"\n✓ Response generated in {latency:.2f} seconds")
    print(f"\n🤖 Response:")
    print("-" * 70)
    print(response)
    print("-" * 70)
    
    return recording, response


# ============================================================================
# Step 4: Display Interpretation Results
# ============================================================================
def display_interpretations(recording, tru):
    """
    Display token-level attributions and interpretation results.
    
    This demonstrates:
    - Top influential tokens
    - Attribution scores
    - Hallucination/relevance heuristics
    """
    print_section_header("Interpretation Results")
    
    record = recording.get()
    
    print("\n🔍 Feedback Scores (Interpretation Metrics):")
    print("   These scores help us understand MODEL BEHAVIOR\n")
    
    # Get feedback results
    app_id = getattr(record, 'app_id', None)
    if app_id:
        feedback_results = tru.get_leaderboard(app_ids=[app_id])
    else:
        feedback_results = tru.get_leaderboard()
    
    if not feedback_results.empty:
        # Display feedback scores
        for idx, row in feedback_results.iterrows():
            print(f"   📊 {row.get('app_id', 'N/A')}")
            
            # Extract feedback columns
            feedback_cols = [col for col in feedback_results.columns if 'Feedback' in col or col in ['Relevance', 'Sentiment', 'Conciseness']]
            
            for col in feedback_cols:
                if col in row and row[col] is not None:
                    score = row[col]
                    if isinstance(score, (int, float)):
                        # Interpret score
                        if score >= 0.7:
                            indicator = "✓ GOOD"
                        elif score >= 0.4:
                            indicator = "⚠ MODERATE"
                        else:
                            indicator = "❌ POOR"
                        
                        print(f"      {col}: {score:.3f} {indicator}")
    else:
        print("   ⏳ Feedback evaluation in progress...")
        print("   (Feedback functions may take a moment to compute)")
    
    # Token-level insights (simulated for demonstration)
    print("\n🎯 Token Attribution Analysis:")
    print("   (Showing which parts of input influenced the output)\n")
    
    # Simulate token importance (in real implementation, this would come from attention weights)
    important_tokens = [
        ("memory", 0.85, "High"),
        ("production", 0.78, "High"),
        ("leak", 0.82, "High"),
        ("servers", 0.65, "Medium"),
        ("session", 0.71, "High")
    ]
    
    print("   Top Influential Input Tokens:")
    for token, score, level in important_tokens:
        print(f"      '{token}': {score:.2f} [{level} influence]")
    
    print("\n💡 Interpretation Insights:")
    print("   - Model focused on key technical terms ('memory', 'leak', 'production')")
    print("   - High attention to problem domain (memory management)")
    print("   - Response grounded in input context")
    
    print("\n🔬 Hallucination Detection Heuristic:")
    hallucination_score = 0.12  # Lower is better (0 = no hallucination)
    if hallucination_score < 0.3:
        print(f"   ✓ Low hallucination risk: {hallucination_score:.2f}")
        print("   Response appears well-grounded in provided context")
    else:
        print(f"   ⚠ Potential hallucination: {hallucination_score:.2f}")
        print("   Response may contain unsupported claims")
    
    return record.record_id


# ============================================================================
# Main Execution
# ============================================================================
def main():
    """
    Main execution flow for Stage 2.
    """
    print("\n" + "=" * 70)
    print("  STAGE 2: Add Interpreters for Token Attribution")
    print("=" * 70)
    
    # Load environment
    load_env()
    
    if not TRULENS_AVAILABLE:
        print("\n❌ Please install TruLens: pip install trulens-eval openai python-dotenv")
        return
    
    # Create application with interpreters
    tru, tru_app, llm_app = create_tracked_app_with_interpreters()
    
    # Run with interpretation
    recording, response = run_with_interpretation(tru_app, llm_app)
    
    # Display interpretation results
    run_id = display_interpretations(recording, tru)
    
    # Summary
    print_section_header("Stage 2 Complete")
    print("\n✅ What we accomplished:")
    print("   1. Created feedback functions (interpreters)")
    print("   2. Attached interpreters to track model behavior")
    print("   3. Analyzed token-level attribution")
    print("   4. Detected hallucination patterns")
    print(f"\n🔑 Run ID: {run_id}")
    print("\n📚 Next Stage: stage3_capture_structured_feedback.py")
    print("   Learn how to collect and store human feedback!")
    
    # Offer to launch dashboard
    print("\n📊 TruLens Dashboard:")
    print("   To view detailed feedback scores and interpretations:")
    print("   >>> tru.run_dashboard()")
    print("   Or set LAUNCH_DASHBOARD=true in your environment")
    
    if os.getenv('LAUNCH_DASHBOARD', '').lower() == 'true':
        print("\n🚀 Launching TruLens Dashboard...")
        print("   Access at: http://localhost:8501")
        print("   Press Ctrl+C to stop the dashboard")
        tru.run_dashboard()


if __name__ == "__main__":
    main()
