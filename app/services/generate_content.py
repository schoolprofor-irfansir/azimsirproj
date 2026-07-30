from app.database import Session
from app.models import Chapter
from .graph import graph

def generate_content(chapter_id: int):

    db = Session()

    try:
        chapter = (
            db.query(Chapter)
            .filter(Chapter.id==chapter_id)
            .first()
        )

        if not chapter:
            return

        state = {
            "chapter_id":chapter.id,
            "files":chapter.notes
        }

        graph.invoke(state)
        chapter.generated_status = "COMPLETED"
    finally:
        db.close()

