import pandas as pd
from pymongo import MongoClient
from pymongo.operations import SearchIndexModel
from langchain_text_splitters import RecursiveCharacterTextSplitter
from anthropic import Anthropic
import dotenv
import os
import pypdf

dotenv.load_dotenv()

class PatientData:
    def __init__(self, patient_name, data_dir='patient_data'):
        # exit if patient cannot be found
        if patient_name not in os.listdir(data_dir):
            print('patient not found')
            return
        # load text files
        self.text_docs = []
        self.structured_docs = []
        text_dir = '/'.join([data_dir, patient_name, 'raw_data', 'documents'])
        for file_name in os.listdir(text_dir):
            file_path = text_dir + '/' + file_name
            with open(file_path, 'r') as text_file:
                new_doc = {'file': file_name, 'patient': patient_name, 'data_type': 'text', 'text': text_file.read()}
                self.text_docs.append(new_doc)
        # load structured files
        structured_dir = '/'.join([data_dir, patient_name, 'raw_data', 'structured'])
        for file_name in os.listdir(structured_dir):
            if file_name.split('.')[-1] != 'csv':
                continue
            file_path = structured_dir + '/' + file_name
            json_doc = pd.read_csv(file_path).to_json()
            new_doc = {'file': file_name, 'patient': patient_name, 'data_type': 'tabular', 'text': json_doc}
            self.structured_docs.append(new_doc) 
    

    def get_text_docs(self):
        return self.text_docs

    def get_structured_docs(self):
        return self.structured_docs


class Literature:
    def __init__(self, path='literature/', chunk_size=1000):
        self.records = []
        for paper in os.listdir(path):
            reader = pypdf.PdfReader(path+paper)
            paper_text = ' '.join([p.extract_text() for p in reader.pages])
            chunks = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size,
                chunk_overlap=50,
                length_function=len,
                separators=["\n\n", "\n", ". ", " ", ""],
            ).split_text(paper_text)
            for c in chunks:
                new_record = {'paper': paper, 'data_type': 'literature', 'text': c}
                self.records.append(new_record)

    def all_entries(self):
        return self.records
        


class MongoDBInterface:
    def __init__(self, uri='localhost:27017', db='caduceus'):
        self.client = MongoClient(host=uri)
        self.db = self.client.get_database(db)

    def retrieve_documents(self, patient_name, collection='patients'):
        patient_data = self.db.get_collection(collection)
        return list(patient_data.find({'patient': patient_name}))

    def keyword_search(self, patient_name, search_term, collection='patients'):
        patient_data = self.db.get_collection(collection)
        result = patient_data.find({"patient": patient_name, "text": {"$regex": search_term}})
        return(list(result))

    def retrieve_literature(self, collection='literature'):
        literature = self.db.get_collection(collection)
        result = literature.find()
        return(list(result))

    def add_literature(self, literature_entries, collection='literature'):
        library = self.db.get_collection(collection)
        library.insert_many(literature_entries)

    def add_data(self, patient_obj, collection='patients'):
        patient_data = self.db.get_collection(collection)
        patient_data.insert_many(patient_obj.get_text_docs())
        patient_data.insert_many(patient_obj.get_structured_docs())


if __name__ == '__main__':
    db_interface = MongoDBInterface()
    all_papers = Literature().all_entries()
    db_interface.add_literature(all_papers)

        