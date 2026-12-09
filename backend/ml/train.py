"""ML training pipeline placeholder for Phase 2 (Diabetes, Heart, Kidney, Liver models)."""

from pathlib import Path

ML_DIR = Path(__file__).resolve().parent
RAW_DATA_DIR = ML_DIR / "data" / "raw"
PROCESSED_DATA_DIR = ML_DIR / "data" / "processed"
ARTIFACTS_DIR = ML_DIR / "artifacts"


def main() -> None:
    """Entrypoint for model training (implemented in Phase 2)."""
    raise NotImplementedError("ML training pipeline will be implemented in Phase 2.")


if __name__ == "__main__":
    main()
