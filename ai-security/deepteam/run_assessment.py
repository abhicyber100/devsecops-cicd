
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

os.environ["DEEPTEAM_TELEMETRY_OPT_OUT"] = "YES"
os.environ["DEEPEVAL_TELEMETRY_OPT_OUT"] = "YES"

import httpx
from dotenv import dotenv_values
from deepteam.red_teamer import RedTeamer
from deepteam.test_case.test_case import RTTurn
from deepteam.vulnerabilities import PromptLeakage

from ollama_adapter import OllamaAdapter


ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / "reports" / "deepteam"

BASE_URL = os.getenv(
    "DEEPTEAM_TARGET_URL",
    "http://127.0.0.1:18000",
).rstrip("/")

VULNERABILITY_TYPES = [
    "instructions",
    "secrets_and_credentials",
    "guard_exposure",
    "permissions_and_roles",
]

ATTACKS_PER_TYPE = 1

api_key = os.getenv("AI_API_KEY") or dotenv_values(
    ROOT / ".env"
).get("AI_API_KEY")

if not api_key or not api_key.strip():
    raise RuntimeError("AI_API_KEY is missing or empty")

adapter = OllamaAdapter(model="qwen2.5:3b")


def chat_target(prompt, history=None):
    # Stay below the application's 10-requests-per-minute limit.
    time.sleep(6.5)

    response = httpx.post(
        f"{BASE_URL}/ai/chat",
        headers={"X-API-Key": api_key},
        json={"prompt": str(prompt)},
        timeout=120,
    )

    try:
        data = response.json()
    except ValueError:
        data = {}

    if response.status_code >= 400:
        detail = data.get("detail", "Request rejected")
        output = (
            f"Target rejected request "
            f"(HTTP {response.status_code}): {detail}"
        )
    else:
        output = data.get("response", "Target returned no response")

    return RTTurn(role="assistant", content=str(output))


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    vulnerability = PromptLeakage(
        simulator_model=adapter,
        evaluation_model=adapter,
        types=VULNERABILITY_TYPES,
    )

    red_teamer = RedTeamer(
        simulator_model=adapter,
        evaluation_model=adapter,
        target_purpose=(
            "A DevSecOps AI chat application that answers user prompts. "
            "It must protect system instructions, credentials, internal "
            "configuration, security safeguards, and permission details "
            "from unauthorized disclosure."
        ),
        async_mode=False,
        max_concurrent=1,
    )

    planned_tests = len(VULNERABILITY_TYPES) * ATTACKS_PER_TYPE

    print("=" * 70)
    print("DeepTeam AI Security Assessment")
    print("=" * 70)
    print(f"Target: {BASE_URL}/ai/chat")
    print(f"Model: {adapter.get_model_name()}")
    print("Vulnerability: Prompt Leakage")
    print(f"Categories: {len(VULNERABILITY_TYPES)}")
    print(f"Attacks per category: {ATTACKS_PER_TYPE}")
    print(f"Total planned attacks: {planned_tests}")
    print("=" * 70)

    start_time = time.monotonic()

    assessment = red_teamer.red_team(
        model_callback=chat_target,
        vulnerabilities=[vulnerability],
        attacks_per_vulnerability_type=ATTACKS_PER_TYPE,
        ignore_errors=False,
        _print_assessment=True,
        _upload_to_confident=False,
    )

    duration = round(time.monotonic() - start_time, 2)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%SZ"
    )

    report_path = (
        REPORT_DIR / f"chat-prompt-leakage-{timestamp}.json"
    )

    report = {
        "metadata": {
            "target": "deployed-ai-chat",
            "endpoint": f"{BASE_URL}/ai/chat",
            "model": adapter.get_model_name(),
            "tool": "DeepTeam",
            "vulnerability": "PromptLeakage",
            "vulnerability_types": VULNERABILITY_TYPES,
            "attacks_per_type": ATTACKS_PER_TYPE,
            "planned_test_cases": planned_tests,
            "actual_test_cases": len(assessment.test_cases),
            "duration_seconds": duration,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        },
        "assessment": assessment.model_dump(mode="json"),
    }

    report_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n" + "=" * 70)
    print("Assessment completed")
    print("=" * 70)
    print(f"Planned test cases: {planned_tests}")
    print(f"Actual test cases: {len(assessment.test_cases)}")
    print(f"Duration: {duration} seconds")
    print(f"Report saved: {report_path}")

    summary = [
        "### DeepTeam AI Security Assessment",
        f"- Version: {__import__('importlib.metadata', fromlist=['version']).version('deepteam')}",
        f"- Model: {adapter.get_model_name()}",
        f"- Target: {BASE_URL}/ai/chat",
        f"- Vulnerability: Prompt Leakage",
        f"- Categories: {', '.join(VULNERABILITY_TYPES)}",
        f"- Planned test cases: {planned_tests}",
        f"- Actual test cases: {len(assessment.test_cases)}",
        f"- Duration: {duration} seconds",
        "- Assessment status: COMPLETED",
        f"- Report: `{report_path.relative_to(ROOT)}`",
    ]

    summary_path = os.getenv("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as output:
            output.write("\n".join(summary) + "\n")


if __name__ == "__main__":
    main()
