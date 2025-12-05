# 🚀 Quick Start Guide

Get up and running with the TruLens LLM Observability Lab in 5 minutes!

## Option 1: Automated Setup (Recommended)

```bash
# Clone or navigate to the project directory
cd feedback-with-trulens

# Run the setup script
./setup.sh

# Navigate to examples
cd trulens

# Run Stage 1
python stage1_basic_call_and_capture.py
```

## Option 2: Manual Setup

### Step 1: Create a Virtual Environment

```bash
# Create a virtual environment
python3 -m venv venv

# Activate the virtual environment
# On Linux/macOS:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-...
```

### Step 4: Run Your First Example

```bash
cd trulens
python stage1_basic_call_and_capture.py
```

## What to Expect

### Stage 1 Output Example

```
======================================================================
  STAGE 1: Basic Call and Capture with TruLens
======================================================================

======================================================================
  Initializing TruLens Session
======================================================================
✓ OPENAI_API_KEY loaded successfully.
✓ TruLens initialized
✓ Data will be stored in: ./default.sqlite
✓ You can view the dashboard with: tru.run_dashboard()

======================================================================
  Creating TruLens-Tracked Application
======================================================================
✓ Application 'SRE_Assistant_v1' wrapped with TruLens tracking

======================================================================
  Making Tracked LLM Call
======================================================================

📋 Input Alert: ALERT-001
   Description: High memory usage detected on production web servers

📝 Prompt length: 283 characters

✓ Response generated in 1.23 seconds

🤖 Response Preview:
----------------------------------------------------------------------
This appears to be a memory leak issue. Recommended actions: 
1) Check application logs for out-of-memory errors. 
2) Review recent code deployments...
----------------------------------------------------------------------

======================================================================
  Captured Metrics
======================================================================

📊 Core Metrics:
   Run ID: abc123def456
   App ID: SRE_Assistant_v1
   Timestamp: 2025-12-04 10:30:45
   Latency: 1.230 seconds

🔧 Model Information:
   Model: gpt-3.5-turbo
   Temperature: 0.7
   Max Tokens: 300

📂 Data Storage:
   Local Database: ./default.sqlite
   Record Status: CAPTURED ✓
```

## Next Steps

1. ✅ Complete Stage 1
2. 📖 Read the output and understand what was tracked
3. 🔄 Move to Stage 2: `python stage2_add_interpreters.py`
4. 📚 Refer to `trulens/README.md` for detailed explanations

## Troubleshooting

### "Module not found" errors

```bash
# Make sure you're in the right environment
pip install trulens-eval openai python-dotenv

# Or if using virtual environment
source venv/bin/activate
pip install -r requirements.txt
```

### "OpenAI API key not found"

The examples will work with mock responses! You'll see:
```
⚠️  WARNING: OPENAI_API_KEY not found in environment.
   The scripts will use mock responses as fallback.
```

To add a real API key:
1. Get key from https://platform.openai.com/api-keys
2. Edit `.env` file
3. Add: `OPENAI_API_KEY=sk-your-key-here`

### Python version issues

Requires Python 3.8+. Check with:
```bash
python3 --version
```

## Learning Path

### Beginner Track (2-3 hours)
- Stage 1: Basic tracking (30 min)
- Stage 2: Interpretability (45 min)
- Stage 3: Feedback collection (45 min)
- Read documentation

### Advanced Track (4-5 hours)
- Complete all 5 stages
- Customize feedback functions
- Modify thresholds for your use case
- Explore TruLens dashboard
- Adapt examples to your domain

### Expert Track (Full Day)
- Complete advanced track
- Integrate with your own application
- Set up production monitoring
- Build custom evaluators
- Deploy to production environment

## Key Files to Explore

```
feedback-with-trulens/
├── README.md                    ← Start here (overview)
├── QUICKSTART.md                ← You are here!
├── requirements.txt             ← Dependencies
├── .env.example                 ← Configuration template
├── setup.sh                     ← Automated setup
└── trulens/
    ├── README.md                ← Detailed guide
    ├── stage1_*.py              ← Run these in order
    ├── stage2_*.py
    ├── stage3_*.py
    ├── stage4_*.py
    └── stage5_*.py
```

## Quick Tips

### Tip 1: Run stages in order
Each stage builds on the previous one. Don't skip ahead!

### Tip 2: Read the console output carefully
The examples are heavily commented and explain what's happening.

### Tip 3: Experiment!
After completing a stage, try modifying the code to see what happens.

### Tip 4: Check the database
After running examples, check `./default.sqlite` to see stored data.

### Tip 5: Use the dashboard
Launch the TruLens dashboard to visualize your data:
```python
from trulens_eval import Tru
Tru().run_dashboard()
```

## Common Questions

**Q: Do I need an OpenAI API key?**  
A: No! The examples include mock responses for learning.

**Q: How long does it take?**  
A: Each stage takes 5-15 minutes to run and understand.

**Q: Can I use this in production?**  
A: Yes! The patterns are production-ready. See deployment guide in README.md.

**Q: What if something breaks?**  
A: Check the Troubleshooting section above, or refer to the detailed README.md.

## Getting Help

- 📖 Read `README.md` for comprehensive documentation
- 📚 Check `trulens/README.md` for stage details
- 🔗 Visit [TruLens Documentation](https://www.trulens.org/)
- 💬 Ask questions on [TruLens GitHub](https://github.com/truera/trulens)

## Success Checklist

- [ ] Dependencies installed
- [ ] Environment configured (.env file)
- [ ] Stage 1 runs successfully
- [ ] Understand basic TruLens concepts
- [ ] Ready to proceed to Stage 2

**Once you complete the checklist, you're ready to dive deeper!**

---

**Need more help?** Refer to the main [README.md](README.md) for detailed information.

**Ready to start?** Run: `python trulens/stage1_basic_call_and_capture.py`

Happy learning! 🎓
