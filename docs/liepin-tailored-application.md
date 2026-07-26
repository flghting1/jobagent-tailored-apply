# Liepin Tailored Application Preview

## Overview

This customization adds a job-aware application enhancement layer to JobAgent.

Instead of always using a static greeting, the system can now:

- analyze job metadata against the resume/profile
- estimate match quality
- generate a tailored greeting message
- generate a tailored resume summary
- preview the final message that would be used for delivery

## Added modules

### `src/jobagent/application/jd_analyze.py`
Analyzes job/profile alignment and returns:

- `match_score`
- `jd_keywords`
- `strengths`
- `gaps`
- `tailor_reason`

### `src/jobagent/application/resume_tailor.py`
Builds personalized application content:

- `tailored_message`
- `tailored_resume_text`
- `application_summary`

## Integration points

### `src/jobagent/infra/discovery_state.py`
Injects tailoring into review candidate generation.

### `src/jobagent/application/delivery.py`
Delivery logic prefers:

- `tailored_message`
- then `cloud_greeting`
- then `greeting`

### `src/jobagent/platforms/liepin/apply.py`
Liepin apply flow also prefers:

- `tailored_message`
- then `cloud_greeting`
- then `greeting`

## New CLI capability

A preview command was added for Liepin reviewed decisions:

```bash
python -m jobagent.cli liepin apply preview --input <review.json> --limit 1
