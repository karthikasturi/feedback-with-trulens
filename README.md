# LLM Response Monitoring & Feedback Loop using TruLens

A comprehensive, hands-on lab demonstrating **LLM observability, monitoring, and continuous improvement** using TruLens. This project teaches you how to build production-ready feedback loops that measurably improve LLM application quality.

## 🎯 What You'll Learn

This lab demonstrates the complete lifecycle of LLM observability:

1. **Monitoring** - Track LLM calls, capture metrics, measure performance
2. **Interpretation** - Understand model behavior through token attribution and feedback functions
3. **Feedback Collection** - Capture human evaluations in structured format
4. **Alerting** - Implement SRE-style thresholds and automated alerts
5. **Improvement** - Use feedback to enhance prompts and measure results

**Key Differentiator:** This lab uses **ONLY TruLens** - no LangChain, no LangSmith. Pure, focused observability patterns.

## 🏗️ Project Structure

```
feedback-with-trulens/
├── README.md                          # This file - project overview
├── trulens/                           # Stage-by-stage Python examples
│   ├── stage1_basic_call_and_capture.py      # TruLens basics
│   ├── stage2_add_interpreters.py             # Token attribution & interpretability
│   ├── stage3_capture_structured_feedback.py  # Human feedback collection
│   ├── stage4_metric_alerts_and_thresholds.py # SRE-style monitoring
│   ├── stage5_batch_compare_two_versions.py   # A/B testing & validation
│   └── README.md                      # Detailed stage documentation
└── shared/                            # Shared utilities and data
    ├── utils.py                       # Helper functions
    ├── sample_alerts.json             # Test dataset (incident alerts)
    └── feedback_trulens.jsonl         # Feedback storage
```

## 🚀 Quick Start

### 1. Create a Virtual Environment

```bash
# Create a virtual environment
python3 -m venv venv

# Activate the virtual environment
# On Linux/macOS:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your_openai_api_key_here
```

**Don't have an API key?** No problem! The examples include deterministic mock responses for demonstration.

### 4. Run the Stages

Execute each stage in order:

```bash
cd trulens

# Stage 1: Learn TruLens basics
python stage1_basic_call_and_capture.py

# Stage 2: Add interpretability
python stage2_add_interpreters.py

# Stage 3: Collect human feedback
python stage3_capture_structured_feedback.py

# Stage 4: Set up alerts
python stage4_metric_alerts_and_thresholds.py

# Stage 5: Compare versions
python stage5_batch_compare_two_versions.py
```

## 📚 Why TruLens for LLM Observability?

### The Challenge

Traditional monitoring tools track:
- ✓ Latency
- ✓ Error rates  
- ✓ Throughput

But LLM applications also need:
- ❓ **Response quality** - Is the answer correct and relevant?
- ❓ **Safety** - Are there hallucinations or harmful content?
- ❓ **Consistency** - Do similar inputs produce similar outputs?
- ❓ **Interpretability** - Why did the model give this response?

### The Solution: TruLens

TruLens provides:
- 📊 **Comprehensive metrics** - Relevance, sentiment, conciseness, groundedness
- 🔍 **Token-level attribution** - Understand which inputs influenced outputs
- 🎯 **Feedback functions** - Automated evaluators for quality assessment
- 📈 **Version comparison** - A/B test prompts and models
- 💾 **Historical tracking** - Audit trails for all LLM interactions
- 🖥️ **Interactive dashboard** - Visualize trends and patterns

## 🔄 The Complete Feedback Loop

This lab demonstrates a production-ready feedback loop:

```
┌──────────────────────────────────────────────────────────────┐
│                   FEEDBACK LOOP WORKFLOW                      │
└──────────────────────────────────────────────────────────────┘

   User Input (Incident Alert)
          ↓
   ┌─────────────────┐
   │ LLM Generation  │  ← Stage 1: Track with TruLens
   └─────────────────┘
          ↓
   ┌─────────────────┐
   │ Interpretability │  ← Stage 2: Analyze behavior
   └─────────────────┘
          ↓
   ┌─────────────────┐
   │ Human Feedback   │  ← Stage 3: Collect evaluations
   └─────────────────┘
          ↓
   ┌─────────────────┐
   │ Metric Analysis  │  ← Stage 4: Check thresholds
   └─────────────────┘
          ↓
   ┌─────────────────┐
   │ Improvement?     │  ← Stage 5: Validate changes
   └─────────────────┘
          ↓
   Deploy to Production
          ↓
   (Loop continues with monitoring)
```

## 📖 Stage Summaries

### Stage 1: Basic Call and Capture
**Focus:** TruLens fundamentals  
**Learn:** Initialize TruLens, wrap API calls, capture metrics  
**Output:** Run ID, latency, token counts, costs

### Stage 2: Add Interpreters  
**Focus:** Token-level interpretability  
**Learn:** Feedback functions, attribution analysis, hallucination detection  
**Output:** Relevance scores, token importance, behavioral insights

### Stage 3: Capture Structured Feedback
**Focus:** Human-in-the-loop evaluation  
**Learn:** CLI feedback collection, persistent storage, feedback schema  
**Output:** Structured feedback saved to JSONL, historical audit trail

### Stage 4: Metric Alerts and Thresholds
**Focus:** Production monitoring  
**Learn:** SRE-style alerting, threshold configuration, automated alerts  
**Output:** Severity-based alerts with recommended actions

### Stage 5: Batch Compare Two Versions
**Focus:** A/B testing and validation  
**Learn:** Version comparison, measuring improvements, data-driven decisions  
**Output:** Side-by-side comparison showing 15-50% improvements

For detailed stage documentation, see [`trulens/README.md`](trulens/README.md).

## 🎓 Learning Outcomes

After completing this lab, you will be able to:

✅ **Implement TruLens tracking** for any OpenAI application  
✅ **Design feedback functions** to evaluate response quality  
✅ **Build feedback collection systems** for continuous improvement  
✅ **Set up production monitoring** with alerts and thresholds  
✅ **Measure improvements** from prompt engineering efforts  
✅ **Make data-driven decisions** about model deployments  

## 🔧 Technical Details

### Technologies Used

- **TruLens** - LLM observability and evaluation framework
- **OpenAI API** - LLM provider (GPT-3.5-turbo)
- **Python 3.8+** - Programming language
- **SQLite** - Local data storage (demo) - use PostgreSQL in production
- **JSONL** - Feedback persistence format

### Design Principles

1. **Incremental Learning** - Each stage builds on the previous
2. **Minimal Dependencies** - No LangChain, no LangSmith, pure TruLens
3. **Self-Contained** - All examples run independently
4. **Production-Ready** - Patterns suitable for real deployments
5. **Mock-Friendly** - Works without API keys for learning

### Key Metrics Tracked

| Metric | Description | Ideal Range |
|--------|-------------|-------------|
| **Relevance** | How relevant is the response to the input? | 0.7 - 1.0 |
| **Sentiment** | Tone of the response (positive/negative) | 0.5 - 1.0 |
| **Conciseness** | Is the response appropriately concise? | 0.6 - 1.0 |
| **Hallucination** | Likelihood of unsupported claims | 0.0 - 0.3 |
| **Correctness** | Human-rated factual accuracy | 0.7 - 1.0 |
| **Clarity** | Human-rated understandability | 0.7 - 1.0 |
| **Latency** | Response generation time | < 5 seconds |

## 🌟 Real-World Use Cases

### 1. SRE Incident Assistant (This Lab)
Monitor AI-generated incident analyses for:
- Factual accuracy in root cause analysis
- Hallucinations in recommended actions
- Tone appropriateness during high-severity incidents

### 2. Customer Support Chatbot
Track:
- Response relevance to customer queries
- Sentiment alignment with brand voice
- Hallucination detection for product information

### 3. Code Generation Assistant
Evaluate:
- Code correctness and security
- Explanation clarity
- Consistency across similar requests

### 4. Content Generation
Measure:
- Factual accuracy and originality
- Brand voice consistency
- Plagiarism and copyright risks

## 📊 Expected Results

### Baseline (Version A) Metrics
```
Relevance:       0.70
Clarity:         0.65
Correctness:     0.70
Hallucination:   0.35
```

### Improved (Version B) Metrics
```
Relevance:       0.81  (+15.7% ✓)
Clarity:         0.82  (+26.2% ✓)
Correctness:     0.88  (+25.7% ✓)
Hallucination:   0.18  (-48.6% ✓)
```

**Result:** Measurable improvement across all dimensions from systematic feedback integration!

## 🛠️ Customization Guide

### Adding Custom Feedback Functions

```python
from trulens_eval import Feedback

# Create custom feedback function
def custom_evaluator(output: str) -> float:
    # Your evaluation logic here
    score = evaluate_output(output)
    return score

# Add to TruLens
f_custom = Feedback(custom_evaluator, name="CustomMetric").on_output()
```

### Adjusting Thresholds

Edit `stage4_metric_alerts_and_thresholds.py`:

```python
class AlertThresholds:
    MIN_RELEVANCE = 0.5      # Adjust based on your requirements
    MAX_HALLUCINATION = 0.4   # Lower = stricter
    MIN_CORRECTNESS = 0.6     # Higher = stricter
```

### Using Your Own Dataset

Replace `shared/sample_alerts.json` with your data:

```json
[
  {
    "id": "your_id",
    "description": "your_input",
    "context": "additional_context"
  }
]
```

Update `build_prompt()` in `shared/utils.py` to match your schema.

## 🚀 Production Deployment

### Scaling Considerations

1. **Database**
   - Development: SQLite (local file)
   - Production: PostgreSQL or MongoDB
   - Configuration: `Tru(database_url="postgresql://...")`

2. **Feedback Collection**
   - Development: CLI prompts
   - Production: Web UI, Slack integration, or API endpoints

3. **Alerting Integration**
   - Connect to: PagerDuty, Opsgenie, Slack
   - Use webhooks or API clients
   - Example: Send alerts to monitoring dashboard

4. **Cost Management**
   - Set OpenAI usage limits
   - Monitor token consumption
   - Cache frequent queries
   - Use cheaper models for evaluation (GPT-3.5 vs GPT-4)

### Security Best Practices

- ✅ Store API keys in environment variables or secret managers
- ✅ Rotate keys regularly
- ✅ Implement rate limiting
- ✅ Sanitize user inputs
- ✅ Audit feedback for sensitive data before storage
- ✅ Use HTTPS for all communications
- ✅ Implement role-based access control for dashboards

## 📈 Monitoring Dashboard

After running any stage, you can launch the TruLens dashboard to visualize metrics:

### Option 1: Automatic Launch (Recommended for Exploration)

Set the environment variable before running stages:

```bash
export LAUNCH_DASHBOARD=true
python stage1_basic_call_and_capture.py
```

The dashboard will automatically launch after the stage completes.

### Option 2: Manual Launch

Run any stage normally, then launch the dashboard:

```python
from trulens.core import Tru

tru = Tru()
tru.run_dashboard()
```

Access at: `http://localhost:8501`

**Dashboard Features:**
- 📊 Metrics over time
- 🔍 Individual run inspection
- 📈 Application leaderboard
- 🗂️ Feedback history
- 📉 Trend analysis
- 🔄 A/B comparison (Stage 5)

## 🤝 Contributing

This is a learning lab, but contributions are welcome:

1. **Add new stages** - Extend the feedback loop
2. **Improve documentation** - Clarify concepts
3. **Add examples** - Show different use cases
4. **Optimize code** - Improve performance
5. **Report issues** - Help others learn

## 📚 Additional Resources

### TruLens Resources
- [Official Documentation](https://www.trulens.org/)
- [GitHub Repository](https://github.com/truera/trulens)
- [Example Notebooks](https://github.com/truera/trulens/tree/main/examples)

### LLM Observability
- [OpenAI Best Practices](https://platform.openai.com/docs/guides/production-best-practices)
- [Prompt Engineering Guide](https://www.promptingguide.ai/)
- [LLM Evaluation Frameworks](https://github.com/eugeneyan/open-llms)

### SRE & Monitoring
- [Google SRE Book](https://sre.google/sre-book/table-of-contents/)
- [Monitoring Best Practices](https://prometheus.io/docs/practices/)

## ❓ FAQ

**Q: Can I use this with models other than OpenAI?**  
A: Yes! TruLens supports Anthropic, Cohere, HuggingFace, and local models. Just change the API client.

**Q: How much does this cost to run?**  
A: Minimal. Each stage makes 1-5 API calls. Total cost: ~$0.01-0.05 per full run with GPT-3.5-turbo.

**Q: Can I run this without an API key?**  
A: Yes! The code includes deterministic mock responses for demonstration purposes.

**Q: How do I integrate this with my existing application?**  
A: Wrap your LLM calls with `@instrument` decorator and create a `TruBasicApp` wrapper. See Stage 1 for examples.

**Q: What's the difference between TruLens and LangSmith?**  
A: TruLens is model-agnostic and framework-independent. LangSmith is tightly coupled to LangChain. TruLens focuses on interpretability and feedback loops.

## 🙏 Acknowledgments

- **TruLens Team** - For building an excellent observability framework
- **OpenAI** - For providing accessible LLM APIs
- **SRE Community** - For monitoring and alerting best practices

## 📄 License

This project is provided for educational purposes. Feel free to use, modify, and distribute.

---

## 🎉 Ready to Get Started?

1. Create a virtual environment: `python3 -m venv venv && source venv/bin/activate`
2. Install dependencies: `pip install -r requirements.txt`
3. Set up your `.env` file with `OPENAI_API_KEY`
4. Navigate to `trulens/` directory
5. Run Stage 1: `python stage1_basic_call_and_capture.py`
6. Follow along with the console output
7. Read `trulens/README.md` for detailed explanations

**Note:** All Python files have been updated to use TruLens 2.5.1+ API (migrated from deprecated `trulens_eval` module).

**Happy monitoring!** 🚀

---

**Questions or Issues?** Open an issue or check the [TruLens documentation](https://www.trulens.org/).
