"""
Stage 1: Basic Call and Capture with TruLens

Teaching Goal:
    Introduce TruLens basic capture: track a single model call (prompt → response).
    Learn how to wrap OpenAI calls with TruLens to capture metrics.

Key Concepts:
    - TruLens session initialization
    - Basic call tracking
    - Metrics: token count, latency, model name, run_id
    - Local data storage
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
    from trulens.core import Tru
    from trulens.core import Feedback
    from trulens.apps.basic import TruBasicApp
    from trulens.apps.app import instrument
    import openai
    TRULENS_AVAILABLE = True
except ImportError as e:
    TRULENS_AVAILABLE = False
    print(f"⚠️  TruLens not installed: {e}")
    print("⚠️  Run: pip install -r requirements.txt")


# ============================================================================
# Teaching Point: Simple LLM Call Wrapper
# ============================================================================
class SimpleLLMApp:
    """
    A minimal wrapper around OpenAI chat completions.
    This will be instrumented by TruLens to capture metrics.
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
        The @instrument decorator allows TruLens to track this call.
        
        Args:
            prompt: Input prompt for the LLM
        
        Returns:
            Generated response text
        """
        # Check if API key is available
        if not self.api_key:
            print("⚠️  Using mock response (no API key)")
            return get_mock_response(prompt)
        
        try:
            # Make OpenAI API call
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
            print("⚠️  Using mock response")
            return get_mock_response(prompt)


# ============================================================================
# Step 1: Initialize TruLens Session
# ============================================================================
def initialize_trulens():
    """
    Initialize TruLens for tracking and evaluation.
    
    TruLens stores data locally in a SQLite database by default.
    Location: ./default.sqlite
    """
    print_section_header("Initializing TruLens Session")
    
    if not TRULENS_AVAILABLE:
        print("❌ TruLens not available. Cannot proceed.")
        return None
    
    # Initialize Tru session
    tru = Tru()
    tru.reset_database()  # Start fresh for this demo
    
    print("✓ TruLens initialized")
    print("✓ Data will be stored in: ./default.sqlite")
    print("✓ You can view the dashboard with: tru.run_dashboard()")
    
    return tru


# ============================================================================
# Step 2: Wrap Application with TruLens
# ============================================================================
def create_tracked_app(app_name: str = "SRE_Assistant_v1"):
    """
    Create a TruLens-tracked application.
    
    Args:
        app_name: Name to identify this application version
    
    Returns:
        TruBasicApp instance for tracking
    """
    print_section_header("Creating TruLens-Tracked Application")
    
    # Create our simple LLM app
    llm_app = SimpleLLMApp()
    
    # Wrap it with TruLens tracking
    tru_app = TruBasicApp(
        llm_app,
        app_id=app_name,
        feedbacks=[]  # We'll add feedbacks in later stages
    )
    
    print(f"✓ Application '{app_name}' wrapped with TruLens tracking")
    
    return tru_app, llm_app


# ============================================================================
# Step 3: Make a Tracked Call and Capture Metrics
# ============================================================================
def make_tracked_call(tru_app, llm_app):
    """
    Execute a tracked LLM call and display metrics.
    
    This demonstrates:
    - How to read metrics from TruLens
    - What information is captured
    - Where data is stored
    """
    print_section_header("Making Tracked LLM Call")
    
    # Load sample alert
    alerts_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "shared", "sample_alerts.json"
    )
    alerts = load_json(alerts_path)
    sample_alert = alerts[0]  # Use first alert
    
    print(f"\n📋 Input Alert: {sample_alert['alert_id']}")
    print(f"   Description: {sample_alert['description']}")
    
    # Build prompt
    prompt = build_prompt(sample_alert)
    print(f"\n📝 Prompt length: {len(prompt)} characters")
    
    # Track execution time
    start_time = time.time()
    
    # Make the call with TruLens tracking
    with tru_app as recording:
        response = llm_app.generate_response(prompt)
    
    end_time = time.time()
    latency = end_time - start_time
    
    print(f"\n✓ Response generated in {latency:.2f} seconds")
    print(f"\n🤖 Response Preview:")
    print("-" * 70)
    print(response[:200] + "..." if len(response) > 200 else response)
    print("-" * 70)
    
    return recording, response, latency


# ============================================================================
# Step 4: Extract and Display Metrics
# ============================================================================
def display_metrics(recording, latency):
    """
    Display captured metrics from the TruLens recording.
    
    How to read metrics:
    - record_id: Unique identifier for this specific call
    - app_id: Application version identifier
    - latency: Time taken to generate response
    - tokens: Input and output token counts (if available)
    - cost: Estimated API cost (if available)
    """
    print_section_header("Captured Metrics")
    
    # Get the record
    record = recording.get()
    
    print("\n📊 Core Metrics:")
    print(f"   Run ID: {record.record_id}")
    print(f"   App ID: {getattr(record, 'app_id', 'N/A')}")
    print(f"   Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"   Latency: {latency:.3f} seconds")
    
    # Try to extract token information
    if hasattr(record, 'cost') and record.cost:
        print(f"\n💰 Cost Information:")
        print(f"   Estimated Cost: ${record.cost.cost:.6f}")
        if hasattr(record.cost, 'n_tokens'):
            print(f"   Total Tokens: {record.cost.n_tokens}")
    
    # Model information
    print(f"\n🔧 Model Information:")
    print(f"   Model: gpt-3.5-turbo (or mock)")
    print(f"   Temperature: 0.7")
    print(f"   Max Tokens: 300")
    
    print("\n📂 Data Storage:")
    print("   Local Database: ./default.sqlite")
    print("   Record Status: CAPTURED ✓")
    
    return record.record_id


# ============================================================================
# Main Execution
# ============================================================================
def main():
    """
    Main execution flow for Stage 1.
    """
    print("\n" + "=" * 70)
    print("  STAGE 1: Basic Call and Capture with TruLens")
    print("=" * 70)
    
    # Load environment
    load_env()
    
    if not TRULENS_AVAILABLE:
        print("\n❌ Please install TruLens: pip install trulens-eval openai python-dotenv")
        return
    
    # Initialize TruLens
    tru = initialize_trulens()
    if not tru:
        return
    
    # Create tracked application
    tru_app, llm_app = create_tracked_app("SRE_Assistant_v1")
    
    # Make tracked call
    recording, response, latency = make_tracked_call(tru_app, llm_app)
    
    # Display metrics
    run_id = display_metrics(recording, latency)
    
    # Summary
    print_section_header("Stage 1 Complete")
    print("\n✅ What we accomplished:")
    print("   1. Initialized TruLens session")
    print("   2. Wrapped OpenAI call with tracking")
    print("   3. Captured metrics: latency, tokens, model info")
    print("   4. Stored data locally in SQLite database")
    print(f"\n🔑 Run ID for this execution: {run_id}")
    print("\n📚 Next Stage: stage2_add_interpreters.py")
    print("   Learn how to add token-level attribution and interpretability!")
    
    # Offer to launch dashboard
    print("\n📊 TruLens Dashboard:")
    print("   To view detailed metrics and visualizations:")
    print("   >>> tru.run_dashboard()")
    print("   Or set LAUNCH_DASHBOARD=true in your environment")
    
    if os.getenv('LAUNCH_DASHBOARD', '').lower() == 'true':
        print("\n🚀 Launching TruLens Dashboard...")
        print("   Access at: http://localhost:8501")
        print("   Press Ctrl+C to stop the dashboard")
        tru.run_dashboard()


if __name__ == "__main__":
    main()
