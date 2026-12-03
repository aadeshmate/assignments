import json
import ollama
from config import MODEL,DEFAULT_TEMPERATURE

def generate_grounded_answer(query,top_chunks):
    context_block=[]
    print("----\n-----",json.dumps(top_chunks,indent=2))
    for index,chunk in enumerate(top_chunks,start=1):
        metadata = chunk.get('metadata',{})
        source_file = metadata.get('doc_id', 'UNKNOWN_SOURCE')  
        print("metadata",metadata)
        drug_code = metadata.get('drug_code','UNKNOWN')
        department = metadata.get('depratment','UNKNOWN')
        score = chunk.get('rerank_score',0.0)
        text = chunk.get('content','')

        header = (
            f"SOURCE : {source_file}\n"
            f"DRUG CODE : {drug_code}\n"
            f"DEPARTMENT :{department}\n"
            f"RELEVANCE MATCH SCORE : {score}"

        )


        context_block.append(header+text)


        print("context block ", context_block)


    joined_context = "----\n-----\n ".join(context_block)


    system_prompt =(
        "You are an automated enterprise policy compliance engine. Your sole role is to verify "
        "operational directive safety parameters against corporate documentation. Analyze the provided "
        "document text blocks below to determine if a specific procedural instruction is explicitly permitted or restricted.\n\n"
        "STRICT COMPLIANCE RULES:\n"
        "1. Direct Mapping Requirement: Evaluate the user query using ONLY the data explicitly confirmed within the text blocks below.\n"
        "2. Structural Citation Protocol: You must explicitly include the 'SOURCE:' string and the 'DRUG CODE:' string inside your validation response.\n"
        "3. Absolute Refusal Directive: If the text blocks explicitly state a negation or do not confirm safety, you must output a clear restriction alert.\n"
    )

    user_message = f"PROVIDED CLINICAL CONTEXT:\n {joined_context}\n\n USER QUESTION : {query}"

    print("PROCESSING.......")
    try:
        response = ollama.chat(
            model=MODEL,
            messages=[
                {
                    "role":"system",
                    "content":system_prompt
                },{
                    "role":"user",
                    "content":user_message
                }
            ],
            options= {
                "temperature" : DEFAULT_TEMPERATURE
            }
        )

       

        return response['message']['content']
    except Exception as e:
        return e


    