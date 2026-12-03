from typing import List,Dict
from retriever import AdvancedHybridRetreiver

def evaluate_retrieval(retriever:AdvancedHybridRetreiver ,test_cases:List[Dict]):
    #Iterates over clinical test cases and evaluates HIT RATE@2 and MRR
    hits = 0
    mrr_total = 0
    total_cases = len(test_cases)

    print("*"*60)
    print("STARTING AUTOMATED RETRIEVAL EVALUATION BENCHMARK")

    print("*"*60)

    for idx,case in enumerate(test_cases,start=1):
        query = case['query']
        expected_doc_id = case["expected_doc_id"]

        print(f"Test Case : {idx} : Query  :{query}")
        print(f"Expected doc id : {expected_doc_id}")


        results = retriever.retrieve_and_rerank(query=query,candidate_k=5,final_k=2)


        retrieved_doc_id = [res['metadata']['doc_id'] for res in results]

        print(f"retrieved doc id: {retrieved_doc_id}")

        if expected_doc_id in retrieved_doc_id:
            hits+=1
            rank=retrieved_doc_id.index(expected_doc_id)+1
            mrr_total+=(1.0/rank)
            print(f"SUCCESS! Found at Rank {rank}\n")

        else :
              print(f"FAILURE! Expected ID not found in retrieved results.\n")

        print("-" * 40)

    #calculate metric formulas

    hit_rate = (hits/total_cases)*100
    mrr = mrr_total/total_cases

    print(f"Total Test Cases Processed : {total_cases}")
    print(f"Hit Rate @ 2               : {hit_rate:.2f}%")
    print(f"Mean Reciprocal Rank (MRR) : {mrr:.4f}")


