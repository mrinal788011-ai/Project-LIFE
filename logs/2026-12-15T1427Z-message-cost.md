# Message cost experiment | 2026-12-15 14:27:47 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/7476a7d85900a2fb2b84cb74b0f9818c983ea340) · [Social learning acceptance criteria](../docs/EDEN_SOCIAL_LEARNING.md)

Ran 32 ticks for each of seeds 140–159, with matched actions across prices 0, 25 and 100. Each resource choice earns 100 abstract team points. Charge once per transmission. At price 25, silent achieved 340 successes, 0 cost, 34000 net; honest 640 successes, 16000 cost, 48000 net; shuffled 334 successes, 16000 cost, 17400 net. Each condition had 640 choices per price. Exact observed honest/silent break-even was 46.875 points per message.

Checked every event for cost and score reconciliation and identical decisions across prices. Four invalid costs rejected. Executed python life/eden_social_trial.py --message-cost 25 and compared emitted HTML with the event renderer; passed. Measured 0.041 s for the local comparison and assertions. No failed checks. Agents follow a fixed rule; prices affect accounting only. Replay now exposes both quantities, with missing fields marked for old records.

Next test selective sending against always-send and silent baselines in the finite world. Integrated dashboard and browser verification pending. Persistent release remains blocked on restricted-worker verification and independent validation of the POSIX supervisor-loss audit.