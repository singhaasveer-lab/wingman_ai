"""Load the slow libraries in the background when the app starts.

The first visit to a tab used to wait while Python loaded scikit-learn and the
screenshot reader. Doing that once at start-up, off the main thread, makes the
first click as quick as every later one. A failure here is harmless: the page
just imports what it needs the usual way.
"""
import threading

_started = False


def _load():
    try:
        import core.coach  # noqa: F401  (pulls in scikit-learn through the knowledge search)
        import core.date_engine  # noqa: F401
        import core.ocr  # noqa: F401
        from core.rag import retrieve_context

        retrieve_context("warm up", top_k=1)
    except Exception:
        pass


def warm_up():
    global _started
    if _started:
        return
    _started = True
    threading.Thread(target=_load, name="wingman-warmup", daemon=True).start()
