from collections.abc import Iterator

from ..morpheme import Morpheme
from ..morphemizers.morphemizer import Morphemizer
from . import thamizhi_wrapper


class ThamizhiMorphemizer(Morphemizer):

    def __init__(self) -> None:
        super().__init__()
        thamizhi_wrapper.import_thamizhi()

    def init_successful(self) -> bool:
            return thamizhi_wrapper.successful_import

    def get_morphemes(self, sentences: list[str]) -> Iterator[list[Morpheme]]:
        for sentence in sentences:
            yield thamizhi_wrapper.get_morphemes_thamizhi(sentence)

    def get_description(self) -> str:
        return "AnkiMorphs: Tamil"