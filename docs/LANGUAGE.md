# LIFE — Language and Emergent Communication Protocol

## Foundation
Teach both agents a bounded, grounded English curriculum during guided education. Start with object labels, actions, properties and simple compositional grammar. English is a persistent reference language, not a restriction on internal representations. Full natural-language competence is a later research goal.

## Emergent communication
Allow agents to invent tokens, gestures, symbols and compositional conventions through cooperative tasks and independent interaction. Do not supply invented vocabulary as discoveries. Compare English-only, emergent-channel and no-communication baselines under matched budgets.

## Interpretation
Record utterance, sender, recipient, context, observed referents, response, outcome, candidate English gloss, evidence, confidence and version. Preserve raw messages. Test meanings through held-out contexts, paraphrases and grounded demonstrations; distinguish inferred translation from agent-provided gloss. Permit ambiguity, semantic drift and unknown meanings. English grounding does not guarantee universal translation.

## Observer
Provide read-only communication logs, original messages, English interpretations, confidence and vocabulary history. Avoid teacher intervention during independent trials. All agent communication remains inside the sandbox.

## Implementation
Begin with bounded symbolic vocabulary and lightweight learned signaling policies, CPU-only, two agents, no external API. Cap message length, rate, vocabulary and log storage. Checkpoint lexicons and policies. Expand grammar only after measuring communication success, generalization, translation accuracy and resource usage. No implementation or experimental results are claimed by this specification.
