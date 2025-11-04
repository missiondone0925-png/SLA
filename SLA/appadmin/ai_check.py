import whisper
from sentence_transformers import SentenceTransformer, util

syllabus = ["Photosynthesis", "Cell Division", "Algebra", "Trigonometry"]  # Add your syllabus topics here

def transcribe_video(video_path):
    model = whisper.load_model("base")
    result = model.transcribe(video_path)
    return result["text"]

def is_video_related(transcript, syllabus_topics=syllabus, threshold=0.5):
    model = SentenceTransformer('all-MiniLM-L6-v2')
    syllabus_embeddings = model.encode(syllabus_topics)
    transcript_embedding = model.encode(transcript)
    similarities = util.cos_sim(transcript_embedding, syllabus_embeddings)[0]
    best_score = similarities.max().item()
    best_topic = syllabus_topics[similarities.argmax().item()]
    return best_score > threshold, best_topic, best_score