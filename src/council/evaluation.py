"""Small transparent evaluation harness for repeatable baseline comparisons."""
from __future__ import annotations
import argparse, asyncio, json
from pathlib import Path
from .config import get_settings
from .providers import build_provider
from .orchestrator import CouncilOrchestrator

async def run_eval(dataset: str, provider_name: str | None = None):
    settings = get_settings()
    provider = build_provider(provider_name, settings)
    engine = CouncilOrchestrator(provider, settings.max_rounds)
    rows = json.loads(Path(dataset).read_text(encoding="utf-8"))
    results = []
    for item in rows:
        result = await engine.deliberate(item["question"], item.get("context", ""), 1)
        results.append({"question": item["question"], "confidence": result.confidence,
                        "consensus": result.consensus_level, "answer": result.answer})
    summary = {"count": len(results),
               "mean_confidence": round(sum(x["confidence"] for x in results)/max(1,len(results)), 3),
               "mean_consensus": round(sum(x["consensus"] for x in results)/max(1,len(results)), 3),
               "results": results}
    print(json.dumps(summary, indent=2))
    return summary

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="configs/evaluation_set.json")
    parser.add_argument("--provider", default=None)
    args = parser.parse_args()
    asyncio.run(run_eval(args.dataset, args.provider))

if __name__ == "__main__":
    main()
