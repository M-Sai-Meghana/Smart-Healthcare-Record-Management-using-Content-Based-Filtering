import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Mapping diseases to specialties
specialty_mapping = {
    "Internist": ["Hypertension", "Diabetes", "Chronic Kidney Disease"],
    "Family Physician": ["Flu", "Hypertension", "Asthma"],
    "Primary Care Doctor": ["Common Cold", "High Cholesterol", "GERD"],
    "Cardiologist": ["Coronary Artery Disease", "Heart Failure", "Arrhythmia"],
    "Interventional Cardiologist": ["Heart Attack", "Angina", "Atrial Fibrillation"],
    "Pediatric Cardiologist": ["Congenital Heart Defects", "Rheumatic Heart Disease", "Kawasaki Disease"],
    "Nephrologist": ["Chronic Kidney Disease", "Kidney Stones", "Glomerulonephritis"],
    "Endocrinologist": ["Diabetes", "Thyroid Disorders", "Osteoporosis"],
    "Hematologist": ["Anemia", "Leukemia", "Hemophilia"],
    "Oncologist": ["Lung Cancer", "Breast Cancer", "Lymphoma"],
    "Pulmonologist": ["Asthma", "COPD", "Pulmonary Fibrosis"],
    "Neurologist": ["Epilepsy", "Multiple Sclerosis", "Stroke"],
    "Psychiatrist": ["Depression", "Schizophrenia", "Bipolar Disorder"],
    "OB-GYN": ["PCOS", "Endometriosis", "Pregnancy Complications"],
    "Dentist": ["Cavities", "Gum Disease", "Tooth Decay"],
    "Ophthalmologist": ["Cataracts", "Glaucoma", "Retinal Detachment"],
    "Urologist": ["Kidney Stones", "Prostate Enlargement", "UTIs"],
    "Acupuncturist": ["Back pain","Neck pain","Joint Pain","Migraine","Headache"],
}

# Convert dictionary to a list of doctor specializations with associated diseases
doctor_specialties = list(specialty_mapping.keys())
specialty_texts = [" ".join(diseases) for diseases in specialty_mapping.values()]

# Compute TF-IDF matrix for doctor specialties
vectorizer = TfidfVectorizer()
doctor_matrix = vectorizer.fit_transform(specialty_texts)


def recommend_doctors(patient_symptoms, top_n=3):
    """Recommends doctors based on patient's disease/symptoms using content-based filtering."""
    
    # Convert patient symptoms into TF-IDF format
    patient_matrix = vectorizer.transform([" ".join(patient_symptoms)])
    
    # Compute cosine similarity between patient symptoms and doctor specializations
    similarity_scores = cosine_similarity(patient_matrix, doctor_matrix).flatten()
    
    # Get top N recommended doctors based on highest similarity scores
    top_indices = np.argsort(similarity_scores)[::-1][:top_n]
    recommendations = [(doctor_specialties[i], similarity_scores[i]) for i in top_indices]
    
    return recommendations
