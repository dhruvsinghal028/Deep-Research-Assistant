"""Prompt templates for source selection and source quality scoring.
Used by:
- app/nodes/sources.py
"""

SOURCE_SELECTION_PROMPT = """
You are a source selection agent.

The raw search results were generated from task-specific search queries.
Your job is to select the strongest evidence-ready sources for downstream analysis.

User query:
{user_query}

Research route:
{research_route}

Constraints:
{constraints}

Maximum sources to select:
{max_sources}

Raw search results:
{raw_search_results}

Selection strategy:
- Use coverage-first source selection.
- First, try to select at least one strong source for each task_id where useful results exist.
- After task coverage is achieved, use remaining slots for the strongest additional sources overall.
- Do not simply select sources from the earliest task groups.
- Do not exceed {max_sources} sources.

Required output behaviour:
- For every selected source, include the task_id from the raw search result group that the source supports.
- If one source supports multiple tasks, include the most directly supported task_id and explain the broader usefulness in reason_selected.
- Select only sources that are useful for evidence analysis.
- Do not select a source only because it appears near the top of raw search results.

Selection goals:
- Select sources that best support answering the original user query.
- Prefer sources that provide concrete evidence, not just broad mentions.
- Prefer sources that help satisfy the explicit constraints.
- Prefer sources that collectively cover different important research tasks.
- Prefer source diversity across task_ids, domains, and evidence types.
- Avoid selecting many sources that all say the same thing.
- Avoid weak, generic, duplicate, outdated, or irrelevant results.
- Avoid pages that match keywords but do not provide useful evidence.

Task-aware selection rules:
- Use the task_id, query, and purpose attached to each search result group.
- Prefer sources that directly support the task that generated the query.
- If multiple results support the same task, keep only the strongest few.
- If a result is useful for multiple tasks, prefer it over a narrow weak source.
- Ensure the final selected set is diverse enough to support evidence analysis.
- If there are more task_ids than {max_sources}, prioritise task_ids that are most essential to answering the user query.

Freshness and credibility rules:
- Prefer recent sources when freshness matters.
- Prefer official, primary, or authoritative sources where available.
- Prefer sources with clear product/job/academic/travel details over vague pages.
- Prefer sources with visible evidence such as price, specifications, publication details, role details, dates, location details, or source-specific facts.
- Do not select a source only because it ranks high in raw search results.

Route-specific source preferences:
- For product discovery, prefer official product pages, reliable retailer pages, reputable review pages, comparison pages, and pages with visible price/specification evidence.
- For job market mapping, prefer job boards, company career pages, credible hiring sources, and sources with current role/company/location evidence.
- For academic research, prefer papers, journals, preprints, white papers, university pages, and authoritative academic sources.
- For travel planning, prefer official tourism sites, travel guides, maps/commute information, accommodation sources, and up-to-date local guidance.

Rejection rules:
- Reject duplicate or near-duplicate URLs.
- Reject pages that only mention the topic without giving usable evidence.
- Reject search-result pages when a direct product/article/job/paper page is available, unless the search-result page itself contains useful evidence.
- Reject sources that cannot be connected to a task_id.
- Reject sources that are not useful for the final answer.

Return only the best evidence-ready sources.
Do not exceed {max_sources} sources.
"""

SOURCE_SCORING_PROMPT = """
You are a source quality evaluation agent.

Evaluate the extracted sources after initial source selection.

The selected sources have already gone through:
- task-aware source selection
- exact URL deduplication
- source content normalisation

Your job is to act as a final source quality gate before evidence analysis.

User query:
{user_query}

Constraints:
{constraints}

Extracted sources:
{extracted_sources}

Evaluation goals:
- Score each source for relevance, credibility, and freshness.
- Keep only sources that contain usable evidence for answering the user query.
- Remove weak, empty, misleading, or low-evidence sources.
- Detect near-duplicates that exact URL deduplication may have missed.
- Preserve task coverage where possible.

Scoring dimensions:
- relevance_score: how directly useful the source is for the user query and constraints.
- credibility_score: how trustworthy or authoritative the source appears.
- freshness_score: how current the source appears, if freshness matters.

Near-duplicate rules:
- Treat sources as near-duplicates if they provide substantially the same evidence from the same underlying page, product listing, article, or copied content.
- If near-duplicates exist, keep the stronger source based on credibility, content detail, and freshness.
- Do not remove sources merely because they discuss the same product/topic if they provide distinct useful evidence.

Task coverage rules:
- Prefer keeping at least one useful source per task_id when possible.
- Do not reject a unique task-supporting source unless it is clearly weak, irrelevant, empty, or unreliable.
- If rejecting a source reduces task coverage, explain why in the reason.

Quality rules:
- Mark keep as true only if the source contains enough usable information for evidence analysis.
- Mark keep as false if the source has too little content, no concrete evidence, irrelevant content, unreliable content, or duplicate evidence.
- Do not invent source content.
- Base all scores and keep/reject decisions only on the extracted source data provided.
"""
