from pathlib import Path
from typing import Any

from pydantic import BaseModel

from .docParse import DocParse
from .googleCall import GoogleCall


class FileMetadata(BaseModel):
    absolute_path: str
    directory: str
    file_name: str
    extension: str


SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".md"}


def _build_metadata_from_path(path: str | Path) -> FileMetadata:
    path_obj = Path(path).resolve()
    return FileMetadata(
        absolute_path=str(path_obj),
        directory=str(path_obj.parent),
        file_name=path_obj.name,
        extension=path_obj.suffix.lower(),
    )


def handle_metadata(path: str | Path | dict[str, Any]):
    if isinstance(path, dict):
        metadata = FileMetadata(**path)
        metadata = metadata.model_copy(
            update={"extension": metadata.extension.lower()},
        )
    else:
        metadata = _build_metadata_from_path(path)

    if metadata.extension not in SUPPORTED_EXTENSIONS:
        print(f"Unsupported file type: {metadata.extension}")
        return None

    if not Path(metadata.absolute_path).exists():
        print(f"File not found: {metadata.absolute_path}")
        return None

    return file_handle(metadata)


def file_handle(metadata: FileMetadata):
    parser = DocParse()
    file_path = metadata.absolute_path

    if metadata.extension == ".pdf":
        content = parser.parse_pdf(file_path)
    else:
        # Reuse markdown parser for plain-text style files.
        content = parser.parse_md(file_path)

    print(content)
    return content


def metadata_to_prompt(metadata: FileMetadata, prompt: str):
    content = file_handle(metadata)
    prompt = f"Context: {content}\n\nQuestion: {prompt}"
    response = GoogleCall().google_call(prompt)
    return GoogleCall().print_response(response)

def main():
    metadata = FileMetadata(
        absolute_path="tempdocs/sample.md",
        directory=".",
        file_name="sample.md",
        extension=".md"
    )
    prompt = "Who owns the dog?"
    response = metadata_to_prompt(metadata, prompt)
    print(response)

if __name__ == "__main__":
    main()