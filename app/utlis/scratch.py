from pathlib import Path

from .metadataHandle import handle_metadata


def _resolve_sample_path() -> Path:
    current = Path(__file__).resolve()
    for parent in [current.parent, *current.parents]:
        candidate = parent / "tempdocs" / "sample.md"
        if candidate.exists():
            return candidate.resolve()
    raise FileNotFoundError("Could not locate tempdocs/sample.md from scratch.py location")


def test_metadata_flow() -> None:
    """Build metadata from tempdocs/sample.md and verify handler output."""
    sample_path = (Path(__file__).resolve().parents[2] / "tempdocs" / "sample.md").resolve()

    metadata = {
        "absolute_path": str(sample_path),
        "directory": str(sample_path.parent),
        "file_name": sample_path.name,
        "extension": sample_path.suffix,
    }

    print("Testing metadata payload:")
    print(metadata)
    print("\nHandler output:")
    handle_metadata(metadata)



test_metadata_flow()
