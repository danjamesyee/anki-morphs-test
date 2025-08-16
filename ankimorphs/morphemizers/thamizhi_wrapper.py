# File: ankimorphs/morphemizers/thamizhi_wrapper.py

from __future__ import annotations
import functools
from types import ModuleType

from ..morpheme import Morpheme

# --- Globals to hold the morphemizer instance and status ---
_thamizhi_analyzer: object | None = None
successful_import: bool = False

def import_thamizhi() -> None:
    """
    Attempts to import and initialize the ThamizhiMorph analyzer.
    This function is called once at startup by ankimorphs_globals.
    """
    global _thamizhi_analyzer, successful_import
    if successful_import:
        return # Already imported successfully

    try:
        from thamizhi.morph import ThamizhiMorph
        _thamizhi_analyzer = ThamizhiMorph()
        successful_import = True
    except ImportError:
        # This will be False if the pip install step was missed
        successful_import = False

# --- The lru_cache decorator speeds things up by caching the results of recent sentences ---
@functools.lru_cache(maxsize=131072)
def get_morphemes_thamizhi(expression: str) -> list[Morpheme]:
    """
    Takes a string of Tamil text and returns a list of Morpheme objects.
    This is the main entry point called by Anki-Morphs for analysis.
    """
    # 1. Assert that the library was successfully imported before proceeding
    assert _thamizhi_analyzer is not None

    # 2. Create an empty list to store the morpheme results
    _morphs: list[Morpheme] = []

    try:
        # 3. Call the main analysis function from the thamizhi-morph library
        analysis_results = _thamizhi_analyzer.analyze(expression)

        # 4. Loop through each result dictionary returned by the analyzer
        for result in analysis_results:
            # 5. Extract the surface form (inflection) and the root form (lemma)
            inflection = result.get('token', '').strip()
            lemma = result.get('lemma', '').strip()

            # 6. Fallback: If no lemma is found, use the inflection itself as the lemma.
            #    This follows the pattern in jieba_wrapper for consistency.
            if not lemma:
                lemma = inflection
            
            # 7. Safety check: Skip adding any results that might be empty
            if not inflection:
                continue

            # 8. Create the Morpheme object and add it to our results list
            _morphs.append(Morpheme(lemma=lemma, inflection=inflection))
        
        # 9. Return the final list
        return _morphs

    except Exception as e:
        # 10. If any error occurs, print it and return the original text as a single morpheme
        print(f"Thamizhi-Morph Wrapper Error: {e}")
        return [Morpheme(lemma=expression, inflection=expression)]