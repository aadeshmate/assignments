
from typing import Dict,List

def chunk_documents(documents:List[Dict[str,str]],
                    chunk_size:int=220,
                    overlap:int=50
                    )->List[Dict]:
    all_chunks=[]
    for doc in documents:
        text = doc["content"].strip()
        print(doc["doc_id"])
        start=0
        chunk_idx=0
       

        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end].strip()

            if chunk_text:
                all_chunks.append(
                    {
                        "chunk_id": f"{doc['doc_id']}_chunk_{chunk_idx}",
                        "content": chunk_text,
                        "metadata":{
                            "doc_id":doc['doc_id'],
                            "drug_code":doc['metadata']['drug_code'],
                            "department":doc['metadata']['department'],
                            "source":doc['metadata']['source']
                        }

                    }
                )

                start=end-overlap
                chunk_idx+=1
    return all_chunks





# if __name__ == "__main__":
#     main()

# documents = [
#   {
#     "doc_id": "doc_1",
#     "title": "Diabetes Management",
#     "content": "Diabetes is a chronic medical condition that affects how the body processes blood glucose. Type 1 diabetes occurs when the immune system attacks insulin-producing cells in the pancreas. Type 2 diabetes occurs when the body becomes resistant to insulin or does not produce enough insulin. Common symptoms include increased thirst, frequent urination, fatigue, blurred vision, and unexplained weight loss. Diabetes management involves regular blood glucose monitoring, a balanced diet, physical activity, and medication when prescribed by a healthcare professional. Patients with Type 2 diabetes may be prescribed medications such as metformin. Regular medical checkups help prevent complications affecting the kidneys, eyes, nerves, and cardiovascular system."
#   },
#   {
#     "doc_id": "doc_2",
#     "title": "Heart Disease and Prevention",
#     "content": "Heart disease refers to several conditions affecting the heart and blood vessels. Common risk factors include high blood pressure, high cholesterol, smoking, obesity, diabetes, and physical inactivity. Symptoms of heart disease may include chest discomfort, shortness of breath, dizziness, and unusual fatigue. Prevention includes maintaining a healthy weight, eating a balanced diet, exercising regularly, avoiding tobacco, and monitoring blood pressure and cholesterol levels. People with diabetes have an increased risk of developing cardiovascular disease. Regular health screenings can help identify risk factors early. Treatment depends on the specific condition and may include lifestyle changes, medication, or medical procedures."
#   },
#   {
#     "doc_id": "doc_3",
#     "title": "Hypertension Management",
#     "content": "Hypertension, commonly known as high blood pressure, is a condition in which the force of blood against artery walls remains consistently elevated. It is often called a silent condition because many people do not experience noticeable symptoms. Uncontrolled hypertension increases the risk of heart attack, stroke, kidney disease, and heart failure. Risk factors include excessive salt consumption, obesity, smoking, excessive alcohol consumption, stress, and lack of physical activity. Management includes reducing sodium intake, exercising regularly, maintaining a healthy weight, and taking prescribed antihypertensive medications. Patients should monitor their blood pressure regularly and follow medical advice. Hypertension and diabetes together can significantly increase the risk of cardiovascular and kidney complications."
#   },
#   {
#     "doc_id": "doc_4",
#     "title": "Kidney Health and Chronic Kidney Disease",
#     "content": "The kidneys filter waste products and excess fluid from the blood and help maintain electrolyte balance. Chronic kidney disease is a condition in which kidney function gradually declines over time. Diabetes and hypertension are two major risk factors for chronic kidney disease. Early kidney disease may not produce noticeable symptoms. As the condition progresses, symptoms may include swelling in the legs, fatigue, changes in urination, and nausea. Prevention and management include controlling blood glucose, maintaining healthy blood pressure, following a balanced diet, and attending regular medical checkups. Doctors may recommend blood tests such as serum creatinine and estimated glomerular filtration rate to assess kidney function. Early detection can help slow disease progression."
#   }
# ]







# Add this test suite variable directly near the bottom or main block of your evaluator.py










