# Temporary-error evidence audit — 22 December 2026

Source snapshot: 7bc8ba8c9ee8ad933f372d35ff4e6d71d117c544. Trial blob 11e24e40cbe2b23953c5df84eceecc1c3243defb; benchmark blob 724fdf64744bba570386d6734160fd7a0201ec86. Original benchmark commit 49125046be0e0a53672cbfb74a2054ca23016d96; developer log commit 72bbe8cfd2dab850c09372598755fdce9fca4008. Inspected via repository connector.

Developer-reported command: python -m life.evaluate_sender_costs --temporary-errors. Seeds 1400–1463, 64 ticks, cost 30. Reported isolated feedback-stop and cost-aware: 261120 points, 4096 messages each. Clustered feedback-stop: 199960 points, 768 messages; cost-aware: 261120 points, 4096 messages. Silent: 208800 points in either condition.

Arithmetic only: clustered feedback-stop successes = (199960+30*768)/100 = 2230. Cost-aware successes = (261120+30*4096)/100 = 3840. Silent successes = 2088. Clustered feedback-stop has 512 successful deliveries (8 per world), hence 1718 successful fallback choices over 3328 silent ticks. These are deductions from reported totals and source, not independent measurements. Difference against cost-aware is -61160; against silence -8840. The fallback success rate 1718/3328 is descriptive only; ticks are not independent samples.

Execution attempt: git ls-remote https://github.com/mrinal788011-ai/Project-LIFE.git HEAD
Exit 128. Raw stderr: fatal: unable to access 'https://github.com/mrinal788011-ai/Project-LIFE.git/': Could not resolve host: github.com
No simulator execution or raw per-seed outputs in this run. All historical measurements remain pending independent reproduction.

Next protocol: preserve one record per seed and policy, with world-tick indexed exogenous disturbance schedules, success/message counts, total utility, recovery time (right-censored at episode end), and safety outcomes. Pair world seeds; use separate tuning seeds and paired world-level bootstrap intervals. Preserve command, commit, Python version, stdout and stderr. CPU latency and peak memory must be measured separately on named hardware. No commercial thresholds or safety changes approved.

Bibliographic verification: Henderson, P., Islam, R., Bachman, P., Pineau, J., Precup, D., & Meger, D. (2018). Deep Reinforcement Learning that Matters. AAAI 32(1), 3207–3214. https://doi.org/10.1609/aaai.v32i1.11694. Original proceedings https://ojs.aaai.org/index.php/AAAI/article/download/11694/11553 and page metadata https://collaborate.princeton.edu/en/publications/deep-reinforcement-learning-that-matters/ checked 22 December 2026. Established reproducibility guidance, not LIFE novelty.
