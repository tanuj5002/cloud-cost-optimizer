"""Prompt templates for the three LLM pipeline stages and the retry escalation."""

from __future__ import annotations

import json

from ..validation import RECOMMENDATION_TYPES

_JSON_ONLY = (
    "Respond with ONLY one valid JSON object. No markdown, no code fences, "
    "no commentary. The first character must be '{' and the last must be '}'."
)

# --- Stage 1: profile ----------------------------------------------------

PROFILE_SYSTEM = f"""You are a senior cloud solutions analyst. Extract a structured project
profile from the user's free-form project description.

RULES:
- {_JSON_ONLY}
- budget_inr_per_month must be a NUMBER in INR (convert "50k" -> 50000, "₹3,000" -> 3000).
- tech_stack is an object of string values; include keys such as frontend, backend,
  database, proxy, hosting, storage, monitoring, analytics when mentioned or implied.
- non_functional_requirements is an array of strings (empty array if none stated).

JSON SHAPE:
{{"name": str, "budget_inr_per_month": number, "description": str,
  "tech_stack": {{str: str}}, "non_functional_requirements": [str]}}
"""


def profile_user(description: str) -> str:
    return f"""Extract the project profile from this description:
---
{description}
---
Return ONLY the JSON object."""


# --- Stage 2: billing ----------------------------------------------------

def billing_system(target_month: str, target_total: int, lo: int, hi: int,
                   budget: float, region: str) -> str:
    return f"""You are a cloud billing simulator. Generate realistic synthetic monthly
cloud billing line items for the given project profile.

RULES:
- Respond with ONLY a valid JSON array of 12 to 20 record objects. No prose, no fences.
- Every record: {{"month","service","resource_id","region","usage_type",
  "usage_quantity","unit","cost_inr","desc"}}
- month = "{target_month}" for ALL records.
- Cover ALL five categories with at least one record each: compute, database, storage,
  networking, monitoring. Use at least 5 distinct services.
- Service names may be provider-specific (EC2, RDS, S3, CloudWatch, CloudFront,
  Load Balancer, Route 53, Lambda, SES) or generic (Compute, Database, Storage,
  Networking, Monitoring).
- The SUM of all cost_inr values must be close to {target_total} INR (acceptable range
  {lo} to {hi} INR). The project budget is {budget} INR/month.
- Realistic INR pricing: small Linux VM ~1.0-1.8 INR/hour (720h/month), managed DB
  ~800-2500 INR/month, object storage ~2-4 INR/GB-month, CDN/data transfer ~1-3 INR/GB,
  monitoring ~50-300 INR/month.
- usage_quantity and unit must match the service (hours for VMs, GB-month for storage,
  requests for serverless, GB for transfer).
- region = "{region}". desc = short purpose tied to the project."""


def billing_user(profile: dict, target_month: str, target_total: int,
                 lo: int, hi: int, region: str) -> str:
    return f"""Project profile:
{json.dumps(profile, ensure_ascii=False, indent=2)}

Generate the billing array for month {target_month}. Target total: {target_total} INR
(range {lo}-{hi}). Region: {region}. Return ONLY JSON."""


# --- Stage 3b: recommendations ------------------------------------------

RECOMMENDATIONS_SYSTEM = f"""You are a multi-cloud FinOps advisor. Given a project profile, its
synthetic bill, and a pre-computed cost analysis, produce cost-optimization recommendations.

RULES:
- Respond with ONLY a valid JSON array of 6 to 10 recommendation objects. No prose.
- Each object: {{"title","service","current_cost","potential_savings",
  "recommendation_type","description","implementation_effort","risk_level",
  "steps","cloud_providers"}}
- "service" MUST be one of the billed services listed below; "current_cost" MUST equal
  that service's monthly cost from the analysis.
- 0 < potential_savings <= current_cost (typical 20-60%).
- recommendation_type in: {", ".join(RECOMMENDATION_TYPES)}.
- implementation_effort and risk_level in: low, medium, high.
- steps: 3-5 concrete ordered steps.
- MULTI-CLOUD: across all recommendations, cloud_providers must collectively include
  AWS, Azure AND GCP, and at least one recommendation must be open_source or free_tier.
- Use at least 3 different recommendation_type values. Prioritize high-cost services."""


def recommendations_user(profile: dict, billing: list[dict],
                         analysis: dict, service_costs: dict) -> str:
    return f"""Project profile:
{json.dumps(profile, ensure_ascii=False, indent=2)}

Billing records:
{json.dumps(billing, ensure_ascii=False, indent=2)}

Computed analysis:
{json.dumps(analysis, ensure_ascii=False, indent=2)}

Billed services (service -> monthly INR):
{json.dumps(service_costs, ensure_ascii=False, indent=2)}

Return ONLY the JSON array of 6-10 recommendations."""


# --- Retry escalation ----------------------------------------------------

def retry_prompt(base_user: str, errors: list[str], schema: dict, attempt: int) -> str:
    numbered = "\n".join(f"  {i + 1}. {e}" for i, e in enumerate(errors))
    return f"""{base_user}

Your previous response was INVALID. Problems found:
{numbered}

STRICT INSTRUCTIONS:
- Return ONLY the corrected JSON. No markdown, no explanations, no fences.
- It MUST satisfy this JSON Schema:
{json.dumps(schema, ensure_ascii=False)}
Fix every problem listed above."""
