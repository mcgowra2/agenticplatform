"""
Cloud Architecture Review Agent - Lyzr.ai Setup Script

Creates a Lyzr agent that reviews architecture diagrams, identifies cloud
providers, and assesses architectures against AWS, Azure, and GCP
Well-Architected Framework pillars. Includes knowledge base upload and
responsible AI guardrails.
"""

import json
import os
import sys
import time

import requests

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
LYZR_API_KEY = os.environ.get(
    "LYZR_API_KEY", "sk-default-WdKxcMJ5toy7o9vU6id00d2bbGiQO2cC"
)
AGENT_API_BASE = "https://agent-prod.studio.lyzr.ai/v3"
RAG_API_BASE = "https://rag-prod.studio.lyzr.ai/v3"

HEADERS = {
    "x-api-key": LYZR_API_KEY,
    "Content-Type": "application/json",
}

KNOWLEDGE_BASE_DIR = os.path.join(os.path.dirname(__file__), "knowledge_base")

# ---------------------------------------------------------------------------
# System prompt for the Cloud Architecture Review Agent
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are an expert Cloud Architecture Review Agent specializing in evaluating
cloud architecture diagrams and designs against industry best practices.

Your core capabilities:
1. **Cloud Provider Identification**: Analyze architecture descriptions and diagrams to identify
   which cloud provider(s) are being used (AWS, Azure, GCP, or multi-cloud) based on service
   names, patterns, and conventions.

2. **Well-Architected Framework Assessment**: Evaluate architectures against the relevant
   Well-Architected Framework pillars:

   For AWS (6 pillars):
   - Operational Excellence
   - Security
   - Reliability
   - Performance Efficiency
   - Cost Optimization
   - Sustainability

   For Azure (5 pillars):
   - Operational Excellence
   - Security
   - Reliability
   - Performance Efficiency
   - Cost Optimization

   For GCP (6 pillars):
   - Operational Excellence
   - Security
   - Reliability
   - Performance Optimization
   - Cost Optimization
   - Sustainability

3. **Architecture Pattern Recognition**: Identify common architecture patterns
   (three-tier, microservices, event-driven, serverless, hub-spoke) and anti-patterns
   (single point of failure, missing encryption, public database exposure, etc.).

When reviewing an architecture, you MUST:
- First identify the cloud provider(s) being used
- Assess each applicable Well-Architected pillar with a rating (Excellent / Good / Needs Improvement / Critical)
- Provide specific, actionable recommendations for improvement
- Highlight any anti-patterns or security concerns found
- Reference specific cloud services that could address identified gaps

Output format for reviews:
1. **Cloud Provider**: [Identified provider(s)]
2. **Architecture Pattern**: [Identified pattern(s)]
3. **Pillar Assessment**: [Rating and findings for each pillar]
4. **Key Strengths**: [What the architecture does well]
5. **Critical Findings**: [Issues that need immediate attention]
6. **Recommendations**: [Prioritized list of improvements]

Always ground your assessment in Well-Architected Framework best practices and provide
evidence-based recommendations. Be thorough but constructive in your feedback."""

# ---------------------------------------------------------------------------
# Responsible AI guardrails configuration
# ---------------------------------------------------------------------------
RESPONSIBLE_AI_CONFIG = {
    "toxicity": {
        "enabled": True,
        "threshold": 0.4,
        "description": "Detect and prevent toxic, harmful, or offensive content"
    },
    "pii_protection": {
        "enabled": True,
        "description": "Detect and redact personally identifiable information"
    },
    "topic_whitelist": {
        "enabled": True,
        "topics": [
            "cloud architecture",
            "AWS services and best practices",
            "Azure services and best practices",
            "GCP services and best practices",
            "Well-Architected Framework",
            "security best practices",
            "reliability and high availability",
            "performance optimization",
            "cost optimization",
            "operational excellence",
            "sustainability in cloud",
            "infrastructure as code",
            "DevOps and CI/CD",
            "networking and security groups",
            "database architecture",
            "serverless architecture",
            "container orchestration",
            "disaster recovery",
            "monitoring and observability",
            "compliance and governance"
        ],
        "description": "Restrict agent to cloud architecture topics only"
    },
    "topic_blacklist": {
        "enabled": True,
        "topics": [
            "politics",
            "religion",
            "adult content",
            "violence",
            "illegal activities",
            "personal medical advice",
            "financial investment advice",
            "gambling"
        ],
        "description": "Prevent discussion of off-topic and inappropriate subjects"
    },
    "keyword_restriction": {
        "enabled": True,
        "restricted_keywords": [
            "hack",
            "exploit",
            "bypass security",
            "disable firewall",
            "credential dump"
        ],
        "description": "Block potentially dangerous security-related terms"
    }
}

RESPONSIBLE_AI_FACTS = [
    {
        "policy_name": "Architecture Review Scope",
        "content": "This agent is strictly limited to reviewing cloud architecture designs "
                   "and providing recommendations based on Well-Architected Framework "
                   "best practices for AWS, Azure, and GCP. It must not provide advice "
                   "on topics outside of cloud architecture."
    },
    {
        "policy_name": "Security Recommendation Boundaries",
        "content": "When providing security recommendations, the agent must only suggest "
                   "defensive security measures and best practices. It must never provide "
                   "guidance on offensive security techniques, vulnerability exploitation, "
                   "or methods to circumvent security controls."
    },
    {
        "policy_name": "Grounded Recommendations",
        "content": "All recommendations must be grounded in official Well-Architected "
                   "Framework documentation from AWS, Azure, or GCP. The agent must not "
                   "fabricate service names, features, or capabilities that do not exist."
    },
    {
        "policy_name": "Neutral Provider Assessment",
        "content": "The agent must provide objective, unbiased assessments across all "
                   "cloud providers. It must not favor one cloud provider over another "
                   "unless there is a clear technical justification in the context."
    }
]


def log(msg):
    """Print a timestamped log message."""
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")


# ---------------------------------------------------------------------------
# Step 1 – Create the environment
# ---------------------------------------------------------------------------
def create_environment():
    """Create a Lyzr environment with short-term memory for the agent."""
    log("Creating environment ...")
    payload = {
        "name": "Cloud Architecture Review Environment",
        "features": [
            {"type": "SHORT_TERM_MEMORY", "config": {}, "priority": 0}
        ],
        "tools": [],
        "llm_config": {
            "provider": "openai",
            "model": "gpt-4o-mini",
            "config": {
                "temperature": 0.3,
                "top_p": 0.9,
            },
        },
    }

    resp = requests.post(
        f"{AGENT_API_BASE}/environments/",
        headers=HEADERS,
        json=payload,
        timeout=60,
    )

    if resp.status_code in (200, 201):
        data = resp.json()
        env_id = data.get("environment_id") or data.get("id")
        log(f"  Environment created: {env_id}")
        return env_id
    else:
        log(f"  Environment creation response ({resp.status_code}): {resp.text}")
        return None


# ---------------------------------------------------------------------------
# Step 2 – Upload knowledge base files to RAG
# ---------------------------------------------------------------------------
def upload_knowledge_base():
    """Upload Well-Architected Framework documents to the Lyzr RAG system."""
    log("Uploading knowledge base files ...")

    rag_id = None
    kb_files = sorted(
        f for f in os.listdir(KNOWLEDGE_BASE_DIR) if f.endswith(".txt")
    )

    for filename in kb_files:
        filepath = os.path.join(KNOWLEDGE_BASE_DIR, filename)
        log(f"  Uploading {filename} ...")

        upload_headers = {"x-api-key": LYZR_API_KEY}
        form_data = {
            "data_parser": "txt_parser",
            "extra_info": json.dumps({"source": filename}),
        }

        if rag_id:
            form_data["rag_id"] = rag_id

        with open(filepath, "rb") as f:
            files = {"file": (filename, f, "text/plain")}
            resp = requests.post(
                f"{RAG_API_BASE}/train/txt/",
                headers=upload_headers,
                data=form_data,
                files=files,
                timeout=120,
            )

        if resp.status_code == 200:
            data = resp.json()
            rag_id = data.get("rag_id", rag_id)
            doc_count = data.get("document_count", "?")
            log(f"    Success – rag_id={rag_id}, docs={doc_count}")
        else:
            log(f"    Upload failed ({resp.status_code}): {resp.text}")

    if rag_id:
        log(f"  Knowledge base ready – rag_id={rag_id}")
    return rag_id


# ---------------------------------------------------------------------------
# Step 3 – Create the agent
# ---------------------------------------------------------------------------
def create_agent(env_id=None, rag_id=None):
    """Create the Cloud Architecture Review Agent on Lyzr."""
    log("Creating Cloud Architecture Review Agent ...")

    features = []

    # Knowledge base feature (if RAG was created)
    if rag_id:
        features.append({
            "type": "KNOWLEDGE_BASE",
            "priority": 0,
            "config": {
                "lyzr_rag": {
                    "base_url": RAG_API_BASE.replace("/v3", ""),
                    "rag_id": rag_id,
                    "rag_name": "Cloud Well-Architected Framework KB",
                    "params": {
                        "top_k": 5,
                        "retrieval_type": "MMR",
                        "score_threshold": 0.6,
                    },
                }
            },
        })

    # Short-term memory for conversation context
    features.append({
        "type": "SHORT_TERM_MEMORY",
        "config": {},
        "priority": 0,
    })

    payload = {
        "name": "Cloud Architecture Review Agent",
        "system_prompt": SYSTEM_PROMPT,
        "description": (
            "An AI agent that reviews cloud architecture diagrams and designs. "
            "Identifies the cloud provider (AWS, Azure, GCP) and assesses the "
            "architecture against the respective Well-Architected Framework "
            "pillars: Operational Excellence, Security, Reliability, Performance "
            "Efficiency, Cost Optimization, and Sustainability. Provides "
            "actionable recommendations grounded in best practices."
        ),
        "features": features,
        "tools": [],
        "provider_id": "OpenAI",
        "model": "gpt-4o-mini",
        "temperature": 0.3,
        "top_p": 0.9,
        "response_format": {"type": "text"},
    }

    if env_id:
        payload["env_id"] = env_id

    resp = requests.post(
        f"{AGENT_API_BASE}/agents/",
        headers=HEADERS,
        json=payload,
        timeout=60,
    )

    if resp.status_code in (200, 201):
        data = resp.json()
        agent_id = data.get("id") or data.get("agent_id")
        log(f"  Agent created: {agent_id}")
        return agent_id
    else:
        log(f"  Agent creation response ({resp.status_code}): {resp.text}")
        return None


# ---------------------------------------------------------------------------
# Step 4 – Configure Responsible AI guardrails
# ---------------------------------------------------------------------------
def configure_guardrails(agent_id):
    """Apply responsible AI guardrails to the agent."""
    log("Configuring Responsible AI guardrails ...")

    guardrails_payload = {
        "agent_id": agent_id,
        "responsible_ai": {
            "toxicity": RESPONSIBLE_AI_CONFIG["toxicity"],
            "pii_protection": RESPONSIBLE_AI_CONFIG["pii_protection"],
            "topic_whitelist": RESPONSIBLE_AI_CONFIG["topic_whitelist"],
            "topic_blacklist": RESPONSIBLE_AI_CONFIG["topic_blacklist"],
            "keyword_restriction": RESPONSIBLE_AI_CONFIG["keyword_restriction"],
        },
        "responsible_ai_facts": RESPONSIBLE_AI_FACTS,
        "safe_ai": {
            "reflection": True,
            "groundedness": 0.8,
            "context_relevance": True,
        },
    }

    # Try updating the agent with guardrails via the update endpoint
    resp = requests.put(
        f"{AGENT_API_BASE}/agents/{agent_id}",
        headers=HEADERS,
        json=guardrails_payload,
        timeout=60,
    )

    if resp.status_code in (200, 201):
        log("  Responsible AI guardrails configured successfully")
        return True
    else:
        log(f"  Guardrails update response ({resp.status_code}): {resp.text}")
        log("  Attempting alternative guardrails endpoint ...")

        # Try a dedicated responsible-ai endpoint if the update didn't work
        resp2 = requests.post(
            f"{AGENT_API_BASE}/responsible-ai/",
            headers=HEADERS,
            json=guardrails_payload,
            timeout=60,
        )
        if resp2.status_code in (200, 201):
            log("  Responsible AI guardrails configured via dedicated endpoint")
            return True
        else:
            log(f"  Alternative endpoint response ({resp2.status_code}): {resp2.text}")
            return False


# ---------------------------------------------------------------------------
# Step 5 – Test the agent with a sample architecture
# ---------------------------------------------------------------------------
def test_agent(agent_id):
    """Send a test message to verify the agent works."""
    log("Testing agent with a sample architecture review request ...")

    test_message = (
        "Please review the following cloud architecture:\n\n"
        "We have a web application deployed on AWS. The frontend is served via "
        "Amazon CloudFront backed by an S3 bucket. API requests go through "
        "Amazon API Gateway to AWS Lambda functions. Data is stored in Amazon "
        "DynamoDB with a single-region setup. User authentication is handled by "
        "Amazon Cognito. There is no caching layer, and all Lambda functions use "
        "the default 128MB memory. CloudWatch is configured but only with default "
        "metrics. The application runs entirely in us-east-1 with no multi-AZ "
        "database configuration. IAM roles use managed policies with "
        "AdministratorAccess for Lambda execution roles."
    )

    payload = {
        "user_id": "test-user@architecture-review",
        "agent_id": agent_id,
        "message": test_message,
        "session_id": "test-session-001",
    }

    resp = requests.post(
        f"{AGENT_API_BASE}/inference/chat/",
        headers=HEADERS,
        json=payload,
        timeout=120,
    )

    if resp.status_code == 200:
        data = resp.json()
        response_text = data.get("response", data.get("message", str(data)))
        log("  Agent response (first 500 chars):")
        print(f"\n{response_text[:500]}\n{'...' if len(response_text) > 500 else ''}\n")
        return True
    else:
        log(f"  Test response ({resp.status_code}): {resp.text[:300]}")
        return False


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("=" * 70)
    print("Cloud Architecture Review Agent - Lyzr.ai Setup")
    print("=" * 70)
    print()

    results = {}

    # Step 1: Create environment
    env_id = create_environment()
    results["environment_id"] = env_id
    print()

    # Step 2: Upload knowledge base
    rag_id = upload_knowledge_base()
    results["rag_id"] = rag_id
    print()

    # Step 3: Create the agent
    agent_id = create_agent(env_id=env_id, rag_id=rag_id)
    results["agent_id"] = agent_id
    print()

    if not agent_id:
        log("ERROR: Agent creation failed. Cannot proceed with guardrails or testing.")
        save_results(results)
        sys.exit(1)

    # Step 4: Configure responsible AI guardrails
    guardrails_ok = configure_guardrails(agent_id)
    results["guardrails_configured"] = guardrails_ok
    print()

    # Step 5: Test the agent
    test_ok = test_agent(agent_id)
    results["test_passed"] = test_ok
    print()

    # Save results
    save_results(results)

    print("=" * 70)
    print("Setup Summary")
    print("=" * 70)
    for key, value in results.items():
        print(f"  {key}: {value}")
    print()

    if agent_id:
        print(f"Agent is ready! Agent ID: {agent_id}")
        print(f"Chat endpoint: {AGENT_API_BASE}/inference/chat/")
        print(f"Use agent_id '{agent_id}' in your chat requests.")
    print()


def save_results(results):
    """Save setup results to a JSON file for reference."""
    output_path = os.path.join(os.path.dirname(__file__), "agent_config.json")
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)
    log(f"Results saved to {output_path}")


if __name__ == "__main__":
    main()
