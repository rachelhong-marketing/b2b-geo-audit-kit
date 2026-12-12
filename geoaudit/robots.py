"""Read robots.txt and say which AI crawlers it blocks.

Two kinds of AI crawler matter, and they are different choices:
- Search and answer crawlers fetch pages so an AI tool can show or cite them. Blocking them keeps you out of AI answers.
- Training crawlers collect pages to train models. Blocking them is a policy choice and does not remove you from AI answers.
Names change, so check each company's current documentation."""
import re

SEARCH_BOTS = {
    "OAI-SearchBot": "OpenAI (ChatGPT search)",
    "ChatGPT-User": "OpenAI (ChatGPT fetching a page for a user)",
    "PerplexityBot": "Perplexity (search index)",
    "Claude-SearchBot": "Anthropic (Claude search)",
    "Claude-User": "Anthropic (Claude fetching a page for a user)",
    "Googlebot": "Google Search, which also feeds Google AI features",
    "Bingbot": "Microsoft Bing, which feeds Microsoft Copilot",
}
TRAINING_BOTS = {
    "GPTBot": "OpenAI (model training)",
    "ClaudeBot": "Anthropic (model training)",
    "Google-Extended": "Google (Gemini training and grounding opt-out)",
    "Applebot-Extended": "Apple (AI training opt-out)",
    "CCBot": "Common Crawl (used by many AI training sets)",
}


def parse(text):
    """Return a list of (agents, rules) groups. rules is a list of (kind, path)."""
    groups, agents, rules, last_was_agent = [], [], [], False
    sitemaps = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        key, val = (x.strip() for x in line.split(":", 1))
        key = key.lower()
        if key == "user-agent":
            if not last_was_agent and (agents or rules):
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(val)
            last_was_agent = True
            continue
        last_was_agent = False
        if key in ("allow", "disallow"):
            rules.append((key, val))
        elif key == "sitemap":
            sitemaps.append(val)
    if agents or rules:
        groups.append((agents, rules))
    return groups, sitemaps


def blocked(groups, bot):
    """True if the whole site is closed to this bot (Disallow: / with no matching Allow: /)."""
    lowered = bot.lower()
    chosen = None
    for agents, rules in groups:
        if any(a.lower() == lowered for a in agents):
            chosen = rules
            break
    if chosen is None:
        for agents, rules in groups:
            if "*" in agents:
                chosen = rules
                break
    if not chosen:
        return False
    disallow_all = any(k == "disallow" and v == "/" for k, v in chosen)
    allow_all = any(k == "allow" and v == "/" for k, v in chosen)
    return disallow_all and not allow_all
