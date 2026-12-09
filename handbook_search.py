"""The handbook search (Module 2), shared by the desk and, from Module 3, the MCP server.

Given: open_collection() and embed_question(). Yours to fill: search() and found_rule_ids().
Nothing here is traced: handler.py traces the search as one step of the message's trace.
"""

import ctypes
import logging
import os
import platform
import re
from pathlib import Path
from typing import List

import chromadb
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

PROJECT_FOLDER = Path(__file__).parent.absolute()
CHROMA_DATA_DIR = PROJECT_FOLDER / "chroma_data"
COLLECTION_NAME = "finance_handbook"
TOP_K = 5  # how many passages a search returns, best first
RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")  # a rule ID such as FIN-001 or AUTO-001


def _fix_windows_stream_limit():
    """Raise the Windows C runtime's open-file limit, which Chroma can exceed."""
    if platform.system() != "Windows":
        return
    try:
        if ctypes.cdll.msvcrt._getmaxstdio() < 2048:
            ctypes.cdll.msvcrt._setmaxstdio(2048)
    except Exception:
        pass


def open_collection():
    """Given: the Chroma collection that build_index.py filled (one passage per rule, cosine distance)."""
    _fix_windows_stream_limit()
    if not CHROMA_DATA_DIR.exists():
        raise FileNotFoundError("The handbook index is missing. Please run: uv run build_index.py")
    client = chromadb.PersistentClient(path=str(CHROMA_DATA_DIR),
                                       settings=chromadb.Settings(anonymized_telemetry=False))
    return client.get_collection(name=COLLECTION_NAME)


def embed_question(question: str) -> List[float]:
    """Given: the question as a vector, made by the same embedding model as the passages.

    One types.Content per text, and the task type RETRIEVAL_QUERY (the passages used RETRIEVAL_DOCUMENT).
    """
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    result = client.models.embed_content(
        model="gemini-embedding-2",
        contents=types.Content(parts=[types.Part(text=question)]),
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY"),
    )
    return result.embeddings[0].values


def search(question: str) -> List[dict]:
    """Return the TOP_K handbook passages closest to the question, best first.

    Use embed_question() and open_collection(), then the collection's query(). Each passage is a dict
    with rule_id, title, text and source (from the passage's metadata), and score: how close it is,
    from 0 to 1, which is 1 minus the cosine distance Chroma returns.
    
    Hybrid search: if the question mentions specific rule IDs (e.g., "Tell me rule FIN-001"), 
    fetch those rules directly by ID and include them in the results.
    """
    # Open the Chroma collection
    collection = open_collection()
    
    # Check if the question mentions specific rule IDs
    mentioned_ids = RULE_ID.findall(question)
    
    # If specific rule IDs are mentioned, fetch them directly
    direct_passages = []
    if mentioned_ids:
        try:
            # Get these specific rules by ID
            direct_results = collection.get(ids=mentioned_ids)
            
            # Build passage dicts for the directly requested rules
            for i in range(len(direct_results["ids"])):
                metadata = direct_results["metadatas"][i]
                passage = {
                    "rule_id": metadata["rule_id"],
                    "title": metadata["title"],
                    "text": metadata["text"],
                    "source": metadata["source"],
                    "score": 1.0  # Perfect match since it was explicitly requested
                }
                direct_passages.append(passage)
        except Exception as e:
            # If fetching by ID fails (e.g., rule doesn't exist), log and continue with semantic search
            logger.debug(f"Could not fetch rules by ID {mentioned_ids}: {e}")
    
    # Embed the question (turn it into a vector)
    embedding = embed_question(question)
    
    # Query Chroma for the TOP_K closest passages (semantic search)
    results = collection.query(
        query_embeddings=[embedding],
        n_results=TOP_K
    )
    
    # Build passage dicts from the semantic search results
    semantic_passages = []
    
    # Chroma returns lists indexed the same way: ids[0][i], distances[0][i], metadatas[0][i]
    # (The outer [0] is because we sent one query; inner index is for each result)
    ids = results["ids"][0]
    distances = results["distances"][0]
    metadatas = results["metadatas"][0]
    
    for i in range(len(ids)):
        # Get metadata for this passage
        metadata = metadatas[i]
        
        # Calculate score: 1 - cosine_distance, clamped to [0, 1]
        distance = distances[i]
        score = max(0.0, min(1.0, 1.0 - distance))
        
        # Build passage dict with metadata fields plus score
        passage = {
            "rule_id": metadata["rule_id"],
            "title": metadata["title"],
            "text": metadata["text"],
            "source": metadata["source"],
            "score": score
        }
        
        semantic_passages.append(passage)
    
    # Combine direct and semantic results
    # Prioritize direct passages (explicitly requested), then add semantic ones
    combined = []
    seen_ids = set()
    
    # Add directly requested rules first (score = 1.0)
    for passage in direct_passages:
        combined.append(passage)
        seen_ids.add(passage["rule_id"])
    
    # Add semantic search results, skipping duplicates
    for passage in semantic_passages:
        if passage["rule_id"] not in seen_ids:
            combined.append(passage)
            seen_ids.add(passage["rule_id"])
    
    # Return top TOP_K results (prioritizing direct matches)
    return combined[:TOP_K]


def found_rule_ids(reply: str, passages: List[dict]) -> List[str]:
    """The rule IDs the reply mentions that the search actually found, in the order the reply first names them.

    A rule ID the search didn't find (for example a made-up FIN-099) is never in the list, so the desk
    never shows it as a source.
    """
    # Extract all rule IDs from the reply using the RULE_ID regex
    mentioned_ids = RULE_ID.findall(reply)
    
    # Build a set of rule IDs that the search actually found
    found_set = {p["rule_id"] for p in passages}
    
    # Filter: keep only IDs that are in found_set, in order mentioned, with no duplicates
    result = []
    seen = set()
    
    for rule_id in mentioned_ids:
        # Only keep if: (1) the search found it, and (2) we haven't added it yet
        if rule_id in found_set and rule_id not in seen:
            result.append(rule_id)
            seen.add(rule_id)
    
    return result
