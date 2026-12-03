import json
from typing import List,Dict
from vector_store import DualVectorStore
from retriever import AdvancedHybridRetreiver
from evalutor import evaluate_retrieval
from generator import generate_grounded_answer
from chunker import chunk_documents

KNOWELDGE_BASE = [
    {
        "doc_id": "doc_cardio_01",
        "title": "DOC_CARDIO_01",
        "metadata": {
            "source": "Cardiology_Protocols.pdf", 
            "department": "Cardiology", 
            "drug_code": "RX-409B"
        },
        "content": "DOC_CARDIO_01: Details standard dosage (50mg twice daily) and states that RX-409B is strictly contraindicated if resting heart rate is below 55 bpm or in patients taking Verapamil."
    },
    {
        "doc_id": "doc_cardio_02",
        "title": "DOC_CARDIO_02",
        "metadata": {
            "source": "Cardiology_Protocols.pdf", 
            "department": "Cardiology", 
            "drug_code": "RX-409C"
        },
        "content": "DOC_CARDIO_02: Details extended-release formulation (100mg once daily) approved for patients with mild bradycardia, noting it must NOT be crushed or split."
    },
    {
        "doc_id": "doc_renal_03",
        "title": "DOC_RENAL_03",
        "metadata": {
            "source": "Nephrology_Guidelines.md", 
            "department": "Nephrology", 
            "drug_code": "RX-812A"
        },
        "content": "DOC_RENAL_03: Specifies dosage reduction by 50% when eGFR falls below 30mL/min."
    },
    {
        "doc_id": "doc_er_04",
        "title": "DOC_ER_04",
        "metadata": {
            "source": "Emergency_Triage_SOP.pdf", 
            "department": "Emergency", 
            "drug_code": "CODE-BLUE-7"
        },
        "content": "DOC_ER_04: Defines immediate epinephrine administration intervals (every 3–5 minutes) during acute anaphylaxis."
    }
]

clinical_test_suite = [
    {
        "query": "What is the standard dosage for RX-409B and what are its strict contraindications regarding heart rate and Verapamil?",
        "expected_doc_id": "doc_cardio_01"
    },
    {
        "query": "Can you crush or split the extended-release 100mg once daily formulation for patients with mild bradycardia?",
        "expected_doc_id": "doc_cardio_02"
    },
    {
        "query": "What are the protocol guidelines for an extended-release option when the patient has a slow resting heart rate?",
        "expected_doc_id": "doc_cardio_02"
    },
    {
        "query": "At what threshold does the eGFR filtration rate require a 50% reduction in dosage for drug code RX-812A?",
        "expected_doc_id": "doc_renal_03"
    },
    {
        "query": "How often should immediate epinephrine injections be administered during acute emergency triage for anaphylaxis under CODE-BLUE-7?",
        "expected_doc_id": "doc_renal_03"
    }
]

def run_advanced_rag_pipeline():

    chunks = chunk_documents(documents=KNOWELDGE_BASE)

    vector_space = DualVectorStore()
    vector_space.process_store(chunks)
    retriever = AdvancedHybridRetreiver(vector_store=vector_space,chunks=chunks)

    query = "What are the protocol guidelines for an extended-release option when the patient has a slow resting heart rate?"
    candidate_chunk = retriever.retrieve_and_rerank(query=query,candidate_k=2,final_k=2)
    evaluate_retrieval(test_cases=clinical_test_suite,retriever=retriever)

    ans = generate_grounded_answer(query,candidate_chunk)


    print("ANSWER : ", ans)

if __name__ == "__main__":
    run_advanced_rag_pipeline()