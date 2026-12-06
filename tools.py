from langchain.tools import tool

import utils
from search import VectorIndex, KeywordSearch

def build_semantic_search(data):
    index = VectorIndex()
    index.generate_embeddings(data)

    @tool
    def semantic_search(query, data_type):
        """peforms a semantic search using a vector index built from patient data
        The data_type variable can be set to 'text', 'tabular', or 'all' """
        return index.search(query, data_type=data_type)

    return semantic_search

def build_literature_search(data):
    index = VectorIndex()
    index.generate_embeddings(data)

    @tool
    def literature_search(query):
        """Performs a semantic search over a collection of medical literature"""
        return index.search(query)

    return literature_search


def build_keyword_search(data):
    search_tool = KeywordSearch(data)

    @tool
    def keyword_search(query):
        """performs a keyword search on patient data using the term provided"""
        return search_tool.search(query)

    return keyword_search