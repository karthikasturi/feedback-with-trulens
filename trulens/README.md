# TruLens LLM Observability - Stage-by-Stage Guide

This directory contains a progressive, hands-on tutorial for implementing LLM observability and feedback loops using **TruLens**. Each stage builds upon the previous one, teaching key concepts incrementally.

## 📋 Prerequisites

### Installation

```bash
pip install trulens-eval openai python-dotenv
```

### Environment Setup

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your_openai_api_key_here
```

**Note:** If you don't have an OpenAI API key, the examples will use deterministic mock responses for demonstration purposes.

## 🗂️ Stage Overview

| Stage | File | Focus | Key Concepts |
|-------|------|-------|--------------|
| 1 | `stage1_basic_call_and_capture.py` | Basic tracking | TruLens initialization, call wrapping, metrics capture |
| 2 | `stage2_add_interpreters.py` | Interpretability | Token attribution, feedback functions, model behavior analysis |
| 3 | `stage3_capture_structured_feedback.py` | Human feedback | CLI feedback collection, JSONL storage, feedback schema |
| 4 | `stage4_metric_alerts_and_thresholds.py` | Monitoring & alerting | SRE-style thresholds, automated alerts, production monitoring |
| 5 | `stage5_batch_compare_two_versions.py` | A/B testing | Version comparison, feedback loop validation, measurable improvements |

---

## 📖 Detailed Stage Descriptions

### Stage 1: Basic Call and Capture

**Teaching Goal:** Understand TruLens fundamentals

**What You'll Learn:**
- Initialize TruLens session
- Wrap OpenAI API calls with tracking
- Capture basic metrics: latency, tokens, model info
- Understand local data storage (SQLite)

**Run:**
```bash
python stage1_basic_call_and_capture.py
```

**Expected Output:**
- TruLens initialization confirmation
- Single LLM call tracked
- Metrics display: run ID, latency, token counts
- Storage location confirmation

**Key Metrics Captured:**
- `run_id`: Unique identifier for this call
- `latency`: Response generation time
- `tokens`: Input/output token counts
- `cost`: Estimated API cost

---

### Stage 2: Add Interpreters

**Teaching Goal:** Go beyond metrics to understand *how* the model thinks

**What You'll Learn:**
- Attach feedback functions (interpreters) to applications
- Analyze token-level importance
- Detect hallucination patterns
- Understand relevance, sentiment, and conciseness scoring

**Run:**
```bash
python stage2_add_interpreters.py
```

**Expected Output:**
- Feedback scores for relevance, sentiment, conciseness
- Token attribution analysis (which input tokens influenced output)
- Hallucination risk assessment
- Interpretability insights

**Key Concept: Interpreters vs Metrics**

| Aspect | Metrics | Interpreters |
|--------|---------|--------------|
| **Granularity** | Aggregate (e.g., avg latency) | Token-level (e.g., token importance) |
| **Purpose** | Monitoring, alerting | Understanding, debugging |
| **Example** | "Response took 1.2s" | "Token 'memory' had 0.85 importance" |

---

### Stage 3: Capture Structured Feedback

**Teaching Goal:** Build the human-in-the-loop feedback mechanism

**What You'll Learn:**
- Design structured feedback schema
- Collect feedback via CLI (interactive)
- Persist feedback to JSONL for analysis
- Attach feedback to TruLens records

**Run:**
```bash
python stage3_capture_structured_feedback.py
```

**Interactive Prompts:**
You'll be asked to rate the model's response:
1. **Correctness** (0.0 - 1.0): How accurate was the response?
2. **Clarity** (0.0 - 1.0): How clear and understandable?
3. **Hallucination** (y/n): Did it make unsupported claims?
4. **Notes**: Free-form observations

**Feedback Schema:**
```json
{
  "run_id": "abc123",
  "alert_id": "ALERT-001",
  "timestamp": "2025-12-04T10:30:00",
  "correctness": 0.8,
  "clarity": 0.75,
  "hallucination_flag": false,
  "notes": "Good analysis but could be more concise"
}
```

**Storage:** `shared/feedback_trulens.jsonl`

---

### Stage 4: Metric Alerts and Thresholds

**Teaching Goal:** Implement production-ready monitoring and alerting

**What You'll Learn:**
- Define quality thresholds for LLM outputs
- Compute aggregated metrics across multiple runs
- Generate alerts when thresholds are violated
- Create actionable alerts for operations teams

**Run:**
```bash
python stage4_metric_alerts_and_thresholds.py
```

**Configurable Thresholds:**

```python
MIN_RELEVANCE = 0.5        # Below = LOW_RELEVANCE alert
MAX_HALLUCINATION = 0.4    # Above = HALLUCINATION alert
MIN_SENTIMENT = 0.3        # Below = NEGATIVE_TONE alert
MIN_CORRECTNESS = 0.6      # Below = LOW_CORRECTNESS alert
MAX_LATENCY = 5.0          # Above = HIGH_LATENCY alert
```

**Alert Severity Levels:**
- 🔴 **CRITICAL**: Immediate action required
- 🟠 **HIGH**: Address within hours
- 🟡 **MEDIUM**: Address within days
- 🔵 **LOW**: Monitor and address in next iteration

**Example Alert:**
```
🔴 Alert: HALLUCINATION_DETECTED
   Severity: CRITICAL
   Metric: hallucination_score
   Value: 0.45
   Threshold: 0.40
   Recommended Action: Investigate model grounding and add explicit constraints
```

---

### Stage 5: Batch Compare Two Versions

**Teaching Goal:** Measure improvements from the feedback loop

**What You'll Learn:**
- Create version A (baseline) and version B (feedback-improved)
- Run batch evaluations on identical datasets
- Compare aggregated metrics side-by-side
- Quantify improvement from feedback loop

**Run:**
```bash
python stage5_batch_compare_two_versions.py
```

**Version Comparison:**

**Version A (Baseline):**
- Standard system prompt: "You are an SRE assistant."
- No special constraints or formatting

**Version B (Improved):**
- Enhanced system prompt with explicit guidelines
- Structured output format (Root Cause → Actions → Prevention)
- Anti-hallucination constraints
- Clarity and conciseness requirements

**Expected Improvements:**
- ✓ Correctness: +15-20%
- ✓ Clarity: +20-25%
- ✓ Hallucination reduction: -40-50%
- ✓ Relevance: +10-15%

**Sample Output:**
```
COMPARISON TABLE
=================================================================================
Metric                         Version A       Version B       Change     Status
---------------------------------------------------------------------------------
correctness                    0.700           0.880           +25.7%     ✓ IMPROVED
clarity                        0.650           0.820           +26.2%     ✓ IMPROVED
hallucination_score            0.350           0.180           -48.6%     ✓ IMPROVED
relevance                      0.700           0.805           +15.0%     ✓ IMPROVED
```

---

## 🔄 The Complete Feedback Loop

```
┌─────────────────────────────────────────────────────────────┐
│                    THE FEEDBACK LOOP                         │
└─────────────────────────────────────────────────────────────┘

1. MONITOR (Stage 1)
   ↓
   Track all LLM calls with TruLens
   Capture: latency, tokens, costs

2. INTERPRET (Stage 2)
   ↓
   Analyze token attribution and model behavior
   Detect: relevance issues, potential hallucinations

3. COLLECT FEEDBACK (Stage 3)
   ↓
   Gather human evaluations
   Capture: correctness, clarity, hallucination flags

4. ALERT (Stage 4)
   ↓
   Compare metrics against thresholds
   Generate: actionable alerts for operations teams

5. IMPROVE & MEASURE (Stage 5)
   ↓
   Incorporate feedback into prompts
   Validate: measurable quality improvements

   ↓ (Loop back to Stage 1 for continuous monitoring)
```

---

## 📊 Viewing TruLens Dashboard

After running any stage, you can launch the interactive TruLens dashboard:

```python
from trulens_eval import Tru

tru = Tru()
tru.run_dashboard()
```

**Dashboard Features:**
- 📈 Metrics visualization over time
- 🔍 Individual run inspection
- 📊 Leaderboard comparing application versions
- 🗂️ Feedback history and trends

**Access:** Open browser to `http://localhost:8501`

---

## 🧪 Console Output Observations

### What to Look For

#### Stage 1
- ✓ Check mark for TruLens initialization
- Run ID (unique identifier like `abc123...`)
- Latency measurement
- Storage location: `./default.sqlite`

#### Stage 2
- Feedback scores (0.0 - 1.0 scale)
- Token attribution analysis
- Hallucination risk assessment
- Status indicators: ✓ GOOD, ⚠ MODERATE, ❌ POOR

#### Stage 3
- Interactive prompts for feedback collection
- Confirmation of feedback saved to JSONL
- Historical feedback display

#### Stage 4
- Alert generation with severity levels
- Metric vs threshold comparisons
- Recommended actions for each alert

#### Stage 5
- Side-by-side version comparison table
- Percentage improvement calculations
- Final validation of feedback loop

---

## 🛠️ Troubleshooting

### Issue: "TruLens not installed"
**Solution:**
```bash
pip install trulens-eval openai python-dotenv
```

### Issue: "OPENAI_API_KEY not found"
**Solution:** Create `.env` file with your API key, or continue with mock responses (for demo purposes)

### Issue: Feedback scores show "⏳ in progress"
**Solution:** Wait a few seconds - TruLens feedback functions may take time to evaluate

### Issue: Dashboard won't launch
**Solution:**
```bash
# Install Streamlit if missing
pip install streamlit

# Then run dashboard
python -c "from trulens_eval import Tru; Tru().run_dashboard()"
```

---

## 📚 Further Learning

### Key TruLens Concepts

**1. Feedback Functions:**
- Pre-built evaluators (relevance, sentiment, conciseness)
- Custom evaluators for domain-specific needs
- LLM-based vs rule-based evaluators

**2. Application Tracking:**
- `TruBasicApp`: Simple function/method wrapping
- `TruChain`: For LangChain applications
- `TruLlama`: For LlamaIndex applications

**3. Metrics vs Interpretability:**
- Metrics = "What happened?" (latency, cost)
- Interpretability = "Why did it happen?" (token attribution)

**4. Feedback Loop Best Practices:**
- Collect feedback continuously, not just during testing
- Set realistic thresholds based on business requirements
- Iterate: monitor → analyze → improve → validate

### Useful TruLens Methods

```python
from trulens_eval import Tru

tru = Tru()

# View all applications
tru.get_apps()

# Get leaderboard (aggregated metrics)
tru.get_leaderboard()

# Get records for specific app
tru.get_records(app_ids=["your_app_id"])

# Reset database (for clean demos)
tru.reset_database()
```

---

## 🎯 Real-World Applications

### Use Cases for This Pattern

1. **SRE Chatbots** (as demonstrated)
   - Monitor response quality for incident analysis
   - Alert on hallucinations in critical situations
   - Improve prompts based on engineer feedback

2. **Customer Support Bots**
   - Track response relevance and sentiment
   - Alert on negative tone or harmful content
   - A/B test different response strategies

3. **Content Generation**
   - Monitor factual accuracy and originality
   - Alert on potential copyright issues
   - Compare model versions for quality

4. **Code Generation Assistants**
   - Track code correctness and security
   - Alert on potentially vulnerable patterns
   - Measure improvement from feedback

---

## 🚀 Production Deployment Checklist

Before deploying to production:

- [ ] Set appropriate threshold values for your use case
- [ ] Configure alert routing (PagerDuty, Slack, email)
- [ ] Set up persistent database (not SQLite for production)
- [ ] Implement cost monitoring and budgets
- [ ] Create runbooks for common alert types
- [ ] Schedule regular feedback collection from users
- [ ] Automate A/B testing for prompt changes
- [ ] Set up dashboard monitoring (Grafana, Datadog)
- [ ] Document escalation procedures
- [ ] Plan for continuous model evaluation

---

## 📞 Support

- **TruLens Documentation:** https://www.trulens.org/
- **TruLens GitHub:** https://github.com/truera/trulens
- **OpenAI Documentation:** https://platform.openai.com/docs

---

## 🎉 Congratulations!

You've completed the TruLens LLM Observability lab. You now understand:

✅ How to track LLM calls with TruLens  
✅ How to interpret model behavior with feedback functions  
✅ How to collect and persist human feedback  
✅ How to implement production monitoring and alerts  
✅ How to measure improvements from the feedback loop  

**Next Steps:**
- Apply these patterns to your own LLM applications
- Customize feedback functions for your domain
- Build dashboards for your operations team
- Continuously iterate on prompts based on feedback

Happy monitoring! 🚀
