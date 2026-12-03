from vector_store import DualVectorStore
from typing import List,Dict
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
from config import CROSS_ENCODER_MODEL
import re
import json
class AdvancedHybridRetreiver:
    def tokenize(self,text:str)->List[str]:
        return re.findall(pattern=r"\w+",string=text.lower())
    
    def __init__(self,vector_store:DualVectorStore,chunks:List[Dict]):
        self.vector_store=vector_store
        self.chunks=chunks

        tokenized_corpus = [self.tokenize(c['content']) for c in chunks]


        self.bm25 = BM25Okapi(corpus=tokenized_corpus)


        self.reranker = CrossEncoder(model_name_or_path=CROSS_ENCODER_MODEL)


   


    def search_bm25(self,query:str,top_k:int=5)->List[Dict]:
        # tokenize query
        query_token = self.tokenize(query)

        #  Get raw relevance scores for every document in the corpus [0.3 0.7 0.1]
        content_score = self.bm25.get_scores(query_token)

        #  sort indices based on scores [1 0 2]
        ranked_indices = sorted(range(len(content_score)),key=lambda i : content_score[i] ,reverse=True)[:top_k]


        hits = []

        for idx in ranked_indices:
            if content_score[idx]>0:
                hits.append(
                    {
                        "chunk_id":self.chunks[idx]['chunk_id'],
                        "content":self.chunks[idx]['content'],
                        "metadata":self.chunks[idx]['metadata'],
                        "bm25score":float(content_score[idx])
                    }
            )


        return hits


    def retrieve_and_rerank(self,query:str,candidate_k:int=5,final_k=2)->List[Dict]:

        # semeantic hits
        semantic_hit = self.vector_store.search_query_infaiss(query=query,top_k=candidate_k)
        #bm25 serach
        keyword_search = self.search_bm25(query=query,top_k=candidate_k)

        rrf_score :Dict[str,float] = {}

        chunk_lookup : Dict[str,Dict] = {}

        k_const = 60


        # print(json.dumps(semantic_hit, indent=2))
        # print(json.dumps(keyword_search, indent=2))

        #it gives indes,item [0,item]
        for rank,item in enumerate(semantic_hit):
            cid = item['chunk_id']
            chunk_lookup[cid]=item
            # print(chunk_lookup)
            #it will check if this has previous value,else add 0.0 not get
            rrf_score[cid]=rrf_score.get(cid,0.0)+(1.0/(k_const+rank+1))
           

        for rank,item in enumerate(keyword_search):
            cid = item['chunk_id']
            chunk_lookup[cid]=item
            rrf_score[cid]=rrf_score.get(cid,0.0)+(1.0/(k_const+rank+1))


        # print(rrf_score)

        fused_ids = sorted(rrf_score,key=lambda id:rrf_score[id],reverse=True)[:candidate_k]

        print(fused_ids)

        candidates = []

        for index in fused_ids:
            candidates.append(chunk_lookup[index])


        # print(candidates)

        if not candidates:
            return []


        pairs = [[query,cand["content"]]for cand in candidates]

        # print(json.dumps(candidates,indent=2))
        rerank_scores = self.reranker.predict(pairs,show_progress_bar=True)

        # print(rerank_scores)


        for chunk,score in zip(candidates,rerank_scores):
            chunk['rerank_score']=float(score)

        # print("-----",candidates)

        reranked_chunk = sorted(candidates,key=lambda x:x['rerank_score'],reverse=True)[:final_k]

        print(json.dumps(reranked_chunk,indent=2))

        return reranked_chunk




        
       






