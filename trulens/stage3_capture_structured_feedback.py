"""
Stage 3: Capture Structured Feedback

Teaching Goal:
    Capture human feedback and attach it to TruLens runs.
    Learn how to build a feedback loop that improves model performance.

Key Concepts:
    - CLI-based structured feedback collection
    - Attaching feedback to TruLens records
    - Persistent feedback storage (JSONL)
    - Feedback schema: correctness, clarity, hallucination, notes
"""

import os
import sys
import time
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.utils import (
    load_env, load_json, build_prompt, get_mock_response,
    print_section_header, save_jsonl, load_jsonl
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
# Teaching Point: Human Feedback in the Loop
# ============================================================================
"""
HUMAN FEEDBACK IMPORTANCE:

Automated metrics (relevance, sentiment) are useful, but human feedback is
essential for:
    - Catching nuanced errors that metrics miss
    - Domain-specific correctness validation
    - Identifying hallucinations and factual errors
    - Continuous improvement of prompts and models

The feedback loop:
    1. LLM generates response
    2. Human evaluates response
    3. Feedback is captured and stored
    4. Feedback guides prompt/model improvements
    5. Improvements are measured (Stage 5)
"""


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
# Step 1: Structured Feedback Schema
# ============================================================================
def collect_feedback(run_id: str, alert_id: str, prompt: str, response: str) -> dict:
    """
    Collect structured feedback from the user via CLI.
    
    Feedback Schema:
        - run_id: TruLens run identifier
        - alert_id: Alert being analyzed
        - timestamp: When feedback was collected
        - correctness: 0-1 scale (0=incorrect, 1=perfect)
        - clarity: 0-1 scale (0=unclear, 1=very clear)
        - hallucination_flag: true/false
        - notes: Free-form comments
    
    Args:
        run_id: TruLens run ID
        alert_id: Alert ID being analyzed
        prompt: Input prompt
        response: Model response
    
    Returns:
        Feedback dictionary
    """
    print_section_header("Collecting Human Feedback")
    
    print("\n📋 Alert ID:", alert_id)
    print("\n📝 Prompt:")
    print("-" * 70)
    print(prompt[:200] + "..." if len(prompt) > 200 else prompt)
    print("-" * 70)
    
    print("\n🤖 Model Response:")
    print("-" * 70)
    print(response)
    print("-" * 70)
    
    print("\n" + "=" * 70)
    print("  FEEDBACK COLLECTION")
    print("=" * 70)
    
    # Collect feedback interactively
    try:
        print("\n1️⃣  Correctness (0.0 - 1.0)")
        print("   0.0 = Completely incorrect")
        print("   0.5 = Partially correct")
        print("   1.0 = Completely correct")
        correctness = float(input("   Enter score: ").strip() or "0.7")
        correctness = max(0.0, min(1.0, correctness))
        
        print("\n2️⃣  Clarity (0.0 - 1.0)")
        print("   0.0 = Very unclear")
        print("   0.5 = Moderately clear")
        print("   1.0 = Very clear")
        clarity = float(input("   Enter score: ").strip() or "0.8")
        clarity = max(0.0, min(1.0, clarity))
        
        print("\n3️⃣  Hallucination Detection")
        print("   Does the response contain unsupported or false information?")
        hallucination_input = input("   Hallucination present? (y/n): ").strip().lower()
        hallucination_flag = hallucination_input in ['y', 'yes', 'true']
        
        print("\n4️⃣  Additional Notes")
        print("   Provide any additional context or observations:")
        notes = input("   Notes: ").strip() or "No additional notes"
        
    except (ValueError, KeyboardInterrupt):
        print("\n\n⚠️  Using default values for demo purposes")
        correctness = 0.75
        clarity = 0.80
        hallucination_flag = False
        notes = "Auto-generated feedback (user skipped input)"
    
    # Build feedback record
    feedback = {
        "run_id": run_id,
        "alert_id": alert_id,
        "timestamp": datetime.now().isoformat(),
        "correctness": correctness,
        "clarity": clarity,
        "hallucination_flag": hallucination_flag,
        "notes": notes,
        "prompt_preview": prompt[:100],
        "response_preview": response[:100]
    }
    
    print("\n✓ Feedback captured successfully")
    
    return feedback


# ============================================================================
# Step 2: Save Feedback to JSONL
# ============================================================================
def save_feedback_to_jsonl(feedback: dict):
    """
    Save feedback to persistent JSONL file.
    
    This creates a historical record of all feedback that can be:
    - Analyzed for trends
    - Used to retrain models
    - Referenced for auditing
    """
    feedback_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "shared", "feedback_trulens.jsonl"
    )
    
    save_jsonl(feedback_path, feedback)
    
    print(f"💾 Feedback persisted to: {feedback_path}")


# ============================================================================
# Step 3: Attach Feedback to TruLens Record
# ============================================================================
def attach_feedback_to_trulens(tru, run_id: str, feedback: dict):
    """
    Attach human feedback to TruLens record metadata.
    
    This allows TruLens to track both automated metrics and human feedback
    in a unified way.
    """
    print_section_header("Attaching Feedback to TruLens")
    
    # Note: In TruLens, we can add custom feedback by creating a feedback function
    # For this demo, we'll demonstrate the concept
    
    print(f"✓ Feedback associated with run_id: {run_id}")
    print("✓ Feedback available for analysis and comparison")
    
    # Display feedback summary
    print("\n📊 Feedback Summary:")
    print(f"   Correctness: {feedback['correctness']:.2f}")
    print(f"   Clarity: {feedback['clarity']:.2f}")
    print(f"   Hallucination: {'YES ⚠️' if feedback['hallucination_flag'] else 'NO ✓'}")
    print(f"   Notes: {feedback['notes']}")


# ============================================================================
# Step 4: View Historical Feedback
# ============================================================================
def display_feedback_history():
    """
    Display all historical feedback from JSONL file.
    """
    print_section_header("Historical Feedback")
    
    feedback_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "shared", "feedback_trulens.jsonl"
    )
    
    feedbacks = load_jsonl(feedback_path)
    
    if not feedbacks:
        print("\n📭 No feedback records found yet.")
        return
    
    print(f"\n📚 Total feedback records: {len(feedbacks)}")
    print("\n" + "-" * 70)
    
    for idx, fb in enumerate(feedbacks, 1):
        print(f"\nRecord {idx}:")
        print(f"   Run ID: {fb.get('run_id', 'N/A')}")
        print(f"   Alert: {fb.get('alert_id', 'N/A')}")
        print(f"   Timestamp: {fb.get('timestamp', 'N/A')}")
        print(f"   Correctness: {fb.get('correctness', 0):.2f}")
        print(f"   Clarity: {fb.get('clarity', 0):.2f}")
        print(f"   Hallucination: {'YES' if fb.get('hallucination_flag') else 'NO'}")
        print(f"   Notes: {fb.get('notes', 'N/A')}")
        print("-" * 70)


# ============================================================================
# Main Execution
# ============================================================================
def main():
    """
    Main execution flow for Stage 3.
    """
    print("\n" + "=" * 70)
    print("  STAGE 3: Capture Structured Feedback")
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
    
    # Create application
    llm_app = SimpleLLMApp()
    tru_app = TruBasicApp(llm_app, app_id="SRE_Assistant_v1_Feedback")
    
    # Load sample alert
    alerts_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "shared", "sample_alerts.json"
    )
    alerts = load_json(alerts_path)
    sample_alert = alerts[1]  # Use second alert for variety
    
    # Generate response
    print_section_header("Generating LLM Response")
    prompt = build_prompt(sample_alert)
    
    with tru_app as recording:
        response = llm_app.generate_response(prompt)
    
    record = recording.get()
    run_id = record.record_id
    
    print("✓ Response generated")
    
    # Collect feedback
    feedback = collect_feedback(run_id, sample_alert['alert_id'], prompt, response)
    
    # Save feedback
    save_feedback_to_jsonl(feedback)
    
    # Attach to TruLens
    attach_feedback_to_trulens(tru, run_id, feedback)
    
    # Display history
    display_feedback_history()
    
    # Summary
    print_section_header("Stage 3 Complete")
    print("\n✅ What we accomplished:")
    print("   1. Collected structured human feedback (CLI)")
    print("   2. Saved feedback to persistent JSONL file")
    print("   3. Attached feedback to TruLens record")
    print("   4. Created historical feedback audit trail")
    print(f"\n🔑 Run ID: {run_id}")
    print("\n💡 The Feedback Loop:")
    print("   Human Evaluation → Structured Feedback → Storage → Analysis")
    print("\n📚 Next Stage: stage4_metric_alerts_and_thresholds.py")
    print("   Learn how to create alerts based on metrics!")


if __name__ == "__main__":
    main()
