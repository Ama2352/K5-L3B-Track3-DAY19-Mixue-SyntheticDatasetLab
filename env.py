"""Seeded, one-step task environment for scheduling work at a Mixue store."""

import argparse
import json
import random
from typing import TypedDict
from urllib.request import Request, urlopen

DEFAULT_MODEL = "qwen3:4b-instruct"
JOBS = {
    "A": "Prepare ingredients",
    "B": "Receive a delivery",
    "C": "Brew tea",
    "D": "Count inventory",
    "E": "Refill topping stations",
    "F": "Clean the service counter",
}
N_SLOTS = 7


class Constraints(TypedDict):
    n_slots: int
    allowed_slots: dict[str, list[int]]
    before: list[list[str]]


class Task(TypedDict):
    id: str
    prompt: str
    answer: Constraints


def reset(seed: int) -> Task:
    """Create a reproducible task with at least one valid schedule."""
    rng = random.Random(seed)
    slots = range(1, N_SLOTS + 1)
    schedule = dict(zip(JOBS, rng.sample(slots, len(JOBS))))
    fixed_jobs = set(rng.sample(list(JOBS), 2))
    allowed_slots = {}
    for job, assigned_slot in schedule.items():
        if job in fixed_jobs:
            allowed_slots[job] = [assigned_slot]
        else:
            alternatives = [slot for slot in slots if slot != assigned_slot]
            allowed_slots[job] = sorted([assigned_slot, rng.choice(alternatives)])

    pairs = [
        (first, second)
        for first in JOBS
        for second in JOBS
        if schedule[first] < schedule[second]
    ]
    before = [list(pair) for pair in sorted(rng.sample(pairs, 3))]

    prompt_lines = [
        "Schedule six tasks in a Mixue store shift.",
        f"Use slots 1 through {N_SLOTS}. Each task takes one slot.",
        "Schedule every task exactly once and put at most one task in each slot.",
        "Allowed slots:",
    ]
    for job, name in JOBS.items():
        choices = ", ".join(map(str, allowed_slots[job]))
        prompt_lines.append(f"- {job} ({name}): {choices}")
    prompt_lines.append("Strict ordering rules:")
    prompt_lines.extend(f"- {first} must finish before {second}." for first, second in before)
    prompt_lines.append(
        'Return only a JSON object with keys "A", "B", "C", "D", "E", "F" '
        "and integer slot numbers as values."
    )

    return {
        "id": f"seed-{seed}",
        "prompt": "\n".join(prompt_lines),
        "answer": {"n_slots": N_SLOTS, "allowed_slots": allowed_slots, "before": before},
    }


def step(action: str) -> str:
    """Submit one model response as-is for the external verifier."""
    if not isinstance(action, str):
        raise TypeError("action must be the raw model response as a string")
    return action


def call_model(
    prompt: str,
    *,
    model: str = DEFAULT_MODEL,
    seed: int = 0,
    temperature: float = 0.0,
    base_url: str = "http://127.0.0.1:11434",
    timeout: float = 120,
) -> str:
    """Send a prompt to Ollama and return its raw response."""
    request = Request(
        f"{base_url.rstrip('/')}/api/generate",
        data=json.dumps({
            "model": model,
            "prompt": prompt,
            "format": "json",
            "stream": False,
            "options": {"seed": seed, "temperature": temperature},
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=timeout) as response:
        output = json.load(response)["response"]
    if not isinstance(output, str):
        raise ValueError("Ollama response field must be a string")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=0, help="Seed for generating the task")
    parser.add_argument("--model", help="Call this Ollama model and print its response")
    parser.add_argument("--model-seed", type=int, help="Ollama seed (defaults to --seed)")
    parser.add_argument("--temperature", type=float, default=0.0, help="Ollama temperature")
    args = parser.parse_args()
    task = reset(args.seed)
    if args.model:
        model_seed = args.seed if args.model_seed is None else args.model_seed
        output = call_model(
            task["prompt"], model=args.model, seed=model_seed, temperature=args.temperature
        )
        print(step(output))
    else:
        print(json.dumps(task, indent=2))


if __name__ == "__main__":
    main()
