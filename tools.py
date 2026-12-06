from langchain.tools import tool

import utils
from search import VectorIndex, KeywordSearch

def build_vector_search(data):
    index = VectorIndex()
    index.generate_embeddings(data)

    @tool
    def semantic_search(query):
        """peforms a semantic search using a vector index built from patient data"""
        return index.search(query)

    return semantic_search


def build_keyword_search(data):
    search_tool = KeywordSearch(data)

    @tool
    def keyword_search(query):
        """performs a keyword search on patient data using the term provided"""
        return search_tool.search(query)

    return keyword_search