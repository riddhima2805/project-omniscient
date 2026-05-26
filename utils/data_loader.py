import json
import logging
import random
from pathlib import Path

logger = logging.getLogger("detective.data_loader")


def read_cases(path: str) -> list:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"dataset file wasnt found: {path}")

    with open(file_path, "r", encoding="utf-8") as f:

        raw_data = json.load(f)

    if not isinstance(raw_data, list):
        raise ValueError("data must be a json array.")

    normalized = [polish_case(c) for c in raw_data]
    logger.info(f"Loaded {len(normalized)} cases from {path}")
    return normalized


def polish_case(case: dict) -> dict:

    victim_raw = case.get("victim", {})
    victim_name = victim_raw.get("name", "Unknown")   if isinstance(victim_raw, dict) else str(victim_raw)

    suspects_raw = case.get("suspects", [])
    label = case.get("label")
    answer = None
    if isinstance(label, int) and 0 <= label < len(suspects_raw):
        answer = suspects_raw[label].get("name")

    if answer is None:
          for s in suspects_raw:
            if s.get("is_murderer"):
                answer = s.get("name")
                break

    suspects_normalized = []
    for s in suspects_raw:
        suspicion = s.get("suspicion", "")
        if isinstance(suspicion, list):
            suspicion = " ".join(suspicion)
        suspects_normalized.append({
            "name": s.get("name", "Unknown"),

            "introduction": s.get("introduction", ""),
            "relation": s.get("relation", ""),
            "suspicion": suspicion,
        })

    return {
        "id": str(case.get("index", "unknown")),
        "crime_scene": {
            "time": case.get("time", "Unknown time"),
            "location": case.get("location", "Unknown location"),
            "victim": victim_name,
        },
        "suspects_raw": suspects_raw,

        "suspects": suspects_normalized,
        "answer": answer,
        "key_que": case.get("key_que", []),
        "initial_information": case.get("initial_information", {}),
    }


def divid_cases(dataset: list, train_ratio: float = 0.65, seed: int = 42) -> tuple:

    rng = random.Random(seed)
    shuffled = dataset.copy()
    rng.shuffle(shuffled)
    split_idx = int(len(shuffled) * train_ratio)
    train_set = shuffled[:split_idx]
    val_set = shuffled[split_idx:]
    logger.info(f"Split: {len(train_set)} train / {len(val_set)} val (seed={seed})")
    return train_set, val_set