"""The service's view of the precheck library.

Everything the service needs from the pipeline goes through the :class:`Pipeline`
protocol, in JSON documents shaped like ``docs/DESIGN.md`` section 3. The service
stores and serves those documents; only this module touches precheck's Python types.

:class:`PrecheckPipeline` is the real implementation. It imports precheck on first
use, so the API process starts without loading the pipeline's heavier dependencies,
and it translates library failures into the service's retry vocabulary: a
:class:`~service.app.errors.TransientError` is retried with backoff, a
:class:`~service.app.errors.PermanentError` fails the job with its code.
"""

from __future__ import annotations

import logging
import tempfile
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, Protocol, cast

from service.app.errors import PermanentError, TransientError, is_transient

if TYPE_CHECKING:
    from precheck.llm import TextProvider
    from service.app.settings import Settings

logger = logging.getLogger(__name__)

Mode = Literal["rules", "llm"]
EventSink = Callable[[dict[str, Any]], None]


@dataclass(frozen=True)
class IngestedPiece:
    document: dict[str, Any]
    """precheck ``Piece`` as JSON. ``pages[].image`` is None: the service stores the images."""
    page_images: list[bytes]
    """One JPEG per page, in page order."""


@dataclass(frozen=True)
class LabelPin:
    setid: str
    version: int


@dataclass(frozen=True)
class Rendition:
    data: bytes
    filename: str
    media_type: str


@dataclass(frozen=True)
class VaultPayload:
    """Annotations for one report, ready for the Vault annotations batch API.

    ``piece_annotations`` reference label anchors through placeholders, because Vault only
    assigns anchor ids when it creates them. The pusher creates the anchors first, then
    :meth:`Pipeline.resolve_anchor_references` swaps the ids in.
    """

    label_annotations: list[dict[str, Any]]
    anchor_keys: list[str]
    """Our anchor id (``<setid>:v<version>:<passage id>``) for each label annotation, in the same order."""
    piece_annotations: list[dict[str, Any]]
    document: dict[str, Any] = field(default_factory=dict)
    """The builder's output, unchanged, for the preview endpoint."""

    @classmethod
    def from_document(cls, document: dict[str, Any]) -> VaultPayload:
        """Split precheck's ``build_payload`` batches into label anchors and piece annotations.

        Label anchor batches are the ones that carry ``anchor_keys``. The pusher re-chunks both
        lists to the configured batch size, so the builder's chunking does not matter here.
        """
        label_annotations: list[dict[str, Any]] = []
        anchor_keys: list[str] = []
        piece_annotations: list[dict[str, Any]] = []
        for batch in document.get("batches", []):
            if "anchor_keys" in batch:
                label_annotations.extend(batch["annotations"])
                anchor_keys.extend(batch["anchor_keys"])
            else:
                piece_annotations.extend(batch["annotations"])
        return cls(label_annotations, anchor_keys, piece_annotations, document)


class LabelNotFound(PermanentError):
    def __init__(self, message: str) -> None:
        super().__init__("label_not_found", message)


class Pipeline(Protocol):
    """What the service needs from the pipeline library."""

    def ingest_piece(self, data: bytes, filename: str, media_type: str) -> IngestedPiece:
        """Text layer first, OCR fallback, plus a rendered JPEG per page."""
        ...

    def resolve_label(self, brand_or_setid: str, as_of: date) -> LabelPin:
        """The DailyMed label version in force on ``as_of``. Raises LabelNotFound."""
        ...

    def load_label(self, setid: str, version: int) -> dict[str, Any]:
        """Fetch and parse one label version into a precheck ``Label`` document."""
        ...

    def embed_passages(self, texts: list[str]) -> list[list[float]] | None:
        """One normalized vector per passage, or None when embeddings are switched off."""
        ...

    def run_check(
        self,
        piece: dict[str, Any],
        label: dict[str, Any],
        *,
        mode: Mode,
        max_llm_calls: int,
        on_event: EventSink,
        before_model_call: Callable[[], None],
    ) -> dict[str, Any]:
        """Run the graph and return the ``Report`` document. ``before_model_call`` runs before every model call."""
        ...

    def build_vault_payload(
        self,
        report: dict[str, Any],
        piece: dict[str, Any],
        label: dict[str, Any],
        *,
        piece_doc_version_id: str,
        label_doc_version_id: str,
    ) -> VaultPayload: ...

    def resolve_anchor_references(
        self, annotations: list[dict[str, Any]], anchor_ids: dict[str, str]
    ) -> list[dict[str, Any]]:
        """Copies of piece annotations whose anchor placeholders now hold the ids Vault assigned."""
        ...

    def label_rendition(self, label: dict[str, Any]) -> Rendition:
        """The file uploaded to Vault as the label document; anchor text indices point into it."""
        ...


class RateLimitedProvider:
    """Wraps a precheck text provider so every real model call first takes a token from the shared bucket.

    It sits under the replay cache, so answers served from the cache never wait for a token.
    """

    def __init__(self, inner: Any, before_call: Callable[[], None]) -> None:
        self._inner = inner
        self._before_call = before_call
        self.name: str = inner.name
        self.model: str = inner.model
        self.family: str = inner.family

    def complete_text(self, system: str, prompt: str, *, max_tokens: int) -> Any:
        self._before_call()
        return self._inner.complete_text(system, prompt, max_tokens=max_tokens)

    def complete_json(self, system: str, prompt: str, *, schema_hint: str, max_tokens: int = 4000) -> Any:
        self._before_call()
        return self._inner.complete_json(system, prompt, schema_hint=schema_hint, max_tokens=max_tokens)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)


def _is_transient_model_error(exc: BaseException) -> bool:
    try:
        import anthropic
    except ImportError:
        return False
    retryable = (
        anthropic.APIConnectionError,
        anthropic.APITimeoutError,
        anthropic.RateLimitError,
        anthropic.InternalServerError,
    )
    if isinstance(exc, retryable):
        return True
    try:
        from precheck.llm import LLMCallError
    except ImportError:
        return False
    return isinstance(exc, LLMCallError) and exc.transient


def transient_in_chain(exc: BaseException) -> bool:
    """True if ``exc`` or any exception it was raised from is worth retrying.

    The library wraps failures in its own types (a ``DailyMedError`` raised from an
    ``httpx.ConnectError``, for example), so the cause chain decides, not the outer type.
    """
    seen: set[int] = set()
    current: BaseException | None = exc
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        if is_transient(current) or _is_transient_model_error(current):
            return True
        current = current.__cause__
    return False


@contextmanager
def _library_errors(action: str) -> Iterator[None]:
    """Re-raise network trouble, throttling and provider overload as TransientError."""
    try:
        yield
    except (TransientError, PermanentError):
        raise
    except Exception as exc:
        if transient_in_chain(exc):
            raise TransientError(f"{action} failed: {exc}") from exc
        raise


class PrecheckPipeline:
    """The real pipeline, backed by the precheck library."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def ingest_piece(self, data: bytes, filename: str, media_type: str) -> IngestedPiece:
        from precheck.pieces import OCRUnavailable, PieceError, load_piece

        with tempfile.TemporaryDirectory(prefix="precheck-pages-") as tmp:
            render_dir = Path(tmp)
            with _library_errors("piece ingestion"):
                try:
                    piece = load_piece(data, filename, ocr="auto", render_dir=render_dir)
                except PieceError as exc:
                    raise PermanentError("piece_unreadable", str(exc)) from exc
                except OCRUnavailable as exc:
                    raise PermanentError("ocr_unavailable", str(exc)) from exc
            images = [(render_dir / f"{page.index}.jpg").read_bytes() for page in piece.pages]
        document = piece.model_dump(mode="json")
        for page in document["pages"]:
            page["image"] = None
        return IngestedPiece(document=document, page_images=images)

    def _dailymed(self) -> Any:
        """A DailyMed client with bounded timeouts: an API request resolving a label must not hang for
        minutes, and a job that gives up early is retried with backoff anyway."""
        from precheck.labels import DailyMedClient

        settings = self._settings
        return DailyMedClient(timeout=settings.dailymed_timeout_seconds, attempts=settings.dailymed_attempts)

    def resolve_label(self, brand_or_setid: str, as_of: date) -> LabelPin:
        from precheck.labels import DailyMedError, resolve_pinned

        with _library_errors("label resolution"), self._dailymed() as client:
            try:
                setid, version = resolve_pinned(brand_or_setid, as_of, client=client)
            except DailyMedError as exc:
                if transient_in_chain(exc):
                    raise
                raise LabelNotFound(f"No DailyMed label for {brand_or_setid!r} as of {as_of}: {exc}") from exc
        return LabelPin(setid=setid, version=int(version))

    def load_label(self, setid: str, version: int) -> dict[str, Any]:
        from precheck.labels import LabelNotAvailable, SPLParseError, load_label

        with _library_errors("label fetch"), self._dailymed() as client:
            try:
                label = load_label(setid, version, client=client)
            except LabelNotAvailable as exc:
                if transient_in_chain(exc):
                    raise
                raise LabelNotFound(f"Label {setid} v{version} is not available: {exc}") from exc
            except SPLParseError as exc:
                raise PermanentError(
                    "label_unparseable", f"Label {setid} v{version} could not be parsed: {exc}"
                ) from exc
        return label.model_dump(mode="json")

    def embed_passages(self, texts: list[str]) -> list[list[float]] | None:
        from precheck.retrieve import EmbeddingsUnavailable, FastEmbedEmbedder, embeddings_enabled

        if not texts or not embeddings_enabled():
            return None
        try:
            vectors = FastEmbedEmbedder().embed(texts)
        except EmbeddingsUnavailable:
            logger.warning("embeddings are enabled but unavailable; storing passages without vectors", exc_info=True)
            return None
        return [[float(x) for x in row] for row in vectors]

    def run_check(
        self,
        piece: dict[str, Any],
        label: dict[str, Any],
        *,
        mode: Mode,
        max_llm_calls: int,
        on_event: EventSink,
        before_model_call: Callable[[], None],
    ) -> dict[str, Any]:
        from precheck.agent import run_check
        from precheck.llm import LLMUnavailable, ReplayMiss
        from precheck.models import Label, Piece

        provider = self._provider(before_model_call) if mode == "llm" else None
        with _library_errors("check"):
            try:
                report = run_check(
                    Piece.model_validate(piece),
                    Label.model_validate(label),
                    mode=mode,
                    provider=provider,
                    max_llm_calls=max_llm_calls,
                    on_event=on_event,
                )
            except LLMUnavailable as exc:
                raise PermanentError("llm_unavailable", str(exc)) from exc
            except ReplayMiss as exc:
                raise PermanentError("replay_miss", str(exc)) from exc
        return report.model_dump(mode="json")

    def build_vault_payload(
        self,
        report: dict[str, Any],
        piece: dict[str, Any],
        label: dict[str, Any],
        *,
        piece_doc_version_id: str,
        label_doc_version_id: str,
    ) -> VaultPayload:
        from precheck.models import Label, Piece, Report
        from precheck.vault import build_payload

        document = build_payload(
            Report.model_validate(report),
            Piece.model_validate(piece),
            Label.model_validate(label),
            piece_doc_version_id=piece_doc_version_id,
            label_doc_version_id=label_doc_version_id,
        )
        return VaultPayload.from_document(document)

    def resolve_anchor_references(
        self, annotations: list[dict[str, Any]], anchor_ids: dict[str, str]
    ) -> list[dict[str, Any]]:
        from precheck.vault import resolve_references

        try:
            return resolve_references(annotations, anchor_ids)
        except KeyError as exc:
            raise PermanentError(
                "vault_payload_invalid", f"A link references an anchor that was not created: {exc}"
            ) from exc

    def label_rendition(self, label: dict[str, Any]) -> Rendition:
        from precheck.models import Label
        from precheck.vault import label_text

        text, _ = label_text(Label.model_validate(label))
        return Rendition(
            data=text.encode("utf-8"),
            filename=f"{label['setid']}-v{label['version']}.txt",
            media_type="text/plain",
        )

    def _provider(self, before_model_call: Callable[[], None]) -> Any:
        """The configured model provider. Only live calls are rate limited; replay cache hits are free."""
        from precheck import llm
        from precheck.paths import data_dir

        settings = self._settings
        model = settings.llm_model or llm.DEFAULT_MODEL
        cache_dir = Path(settings.llm_cache_dir) if settings.llm_cache_dir else data_dir() / "llm_cache"
        if settings.llm_provider == "replay":
            return llm.ReplayProvider(None, cache_dir, strict=True, model=model)
        live = llm.AnthropicProvider(model) if settings.llm_provider == "anthropic" else llm.ClaudeCLIProvider(model)
        limited = RateLimitedProvider(live, before_model_call)
        if settings.llm_cache_dir:
            # The wrapper has the TextProvider interface without subclassing it (precheck is imported lazily).
            return llm.ReplayProvider(cast("TextProvider", limited), cache_dir, strict=settings.llm_replay_strict)
        return limited
