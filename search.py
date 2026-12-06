import utils
import numpy as np
import voyageai


class VectorIndex:
    def __init__(self):
        self.client = voyageai.Client()
        self.embeddings = None

    def generate_embeddings(self, data, model='voyage-4'):
        self.model = model
        self.docs = {item['_id']: item for item in data}
        vectors = self.client.embed([d['text'] for d in self.docs.values()],
                                    model=model, input_type='document').embeddings
        self.embeddings = {d['_id']: v for d, v in zip(self.docs.values(), vectors)}

    def check_vectors(self):
        return self.embeddings is not None

    def get_embeddings(self):
        return self.embeddings

    def search(self, query, data_type='all', k=5):
        # the query must be embedded with the same model as the documents
        query_vector = np.array(self.client.embed([query], model=self.model,
                                                  input_type='query').embeddings[0])
        distances = {}
        for id, e in self.embeddings.items():
            if data_type != 'all' and self.docs[id]['data_type'] != data_type:
                continue
            distances[id] = np.linalg.norm(np.array(e)-query_vector)
        min_distances = sorted(distances.values())[:k]
        result_ids = [key for key in distances if distances[key] in min_distances]
        result_docs = [self.docs[id_value] for id_value in result_ids]
        return result_docs


class KeywordSearch:
    def __init__(self, data):
        self.docs = data

    def search(self, query):
        return [item for item in self.docs if query in item['text']]


if __name__ == '__main__':
    literature = utils.MongoDBInterface().retrieve_literature()
    vector_index = VectorIndex()
    vector_index.generate_embeddings(literature)
    print(vector_index.search('effective chemotherapy for stage II liver cancer',k=3))
