
from sentence_transformers import SentenceTransformer
import chromadb
from config import SENTENCE_TRANSFORMER_MODEL
import faiss
from typing import List,Dict
import numpy as np
class DualVectorStore:
    def __init__(self,chroma_path="./HealthCareSystem/adv_rag_chroma"):
        self.embedding_model = SentenceTransformer(SENTENCE_TRANSFORMER_MODEL)
        self.chroma_client = chromadb.PersistentClient(chroma_path)
        self.collection = self.chroma_client.get_or_create_collection(
            name="Health-Care-System",
            metadata={
                "hnsw:space":"cosine"
            }
        )

        #2 faiss
        self.dimensions = 384
        self.faiss_index = faiss.IndexFlatIP(self.dimensions)
        self.faiss_index_map:List[Dict]=[]

    def process_store(self,chunks:List[Dict]):
        content = []
        metadatas=[]
        ids=[]
        for chunk in chunks:
            content.append(chunk['content'])
            metadatas.append(chunk['metadata'])
            ids.append(chunk['chunk_id'])

        embedding = self.embedding_model.encode(show_progress_bar=True,sentences=content,normalize_embeddings=True)


        #store in chromdb

        self.collection.add(
            embeddings=embedding,
            ids=ids,
            metadatas=metadatas,
            documents=content
        )

        #store in faiss
        self.faiss_index.add(np.array(embedding,dtype=np.float32))

        self.faiss_index_map=chunks

        # print(self.faiss_index_map,"------\n----------",self.faiss_index_map,"-------\n-------",chunks)


    def search_query_inchromdb(self,query:str,top_k:int=5,category_filter:str=None)->List[Dict]:

        query_embedding = self.embedding_model.encode(query,normalize_embeddings=True).tolist()
        where_clause = {"category":category_filter} if category_filter else None

        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k,
            where=where_clause
            )

        # print(results)

        hits = []

        for i in range(len(results['ids'][0])):
            hits.append(
                {
                    "chunk_id":results['ids'][0][i],
                    "content":results['documents'][0][i],
                    "metadata":results['metadatas'][0][i],
                    "score":1.0-results['distances'][0][i]
                }
            )


    def search_query_infaiss(self,query:str,top_k:int=5,category_filter:str=None)->List[Dict]:
        query_embedding = self.embedding_model.encode(
            query,
            normalize_embeddings=True
        ).tolist()


        

        where_clause = {"category":category_filter} if category_filter else None

        scores,indices = self.faiss_index.search(np.array([query_embedding],dtype=np.float32),k=top_k)



        hits = []

        for score,indices in zip(scores[0],indices[0]):
            hits.append(
                {
                    "chunk_id":self.faiss_index_map[indices]['chunk_id'],
                    'content':self.faiss_index_map[indices]['content'],
                    'metadata':self.faiss_index_map[indices]['metadata'],
                    "score": float(score)
                }
            )


        # print(hits)

        return hits


    

