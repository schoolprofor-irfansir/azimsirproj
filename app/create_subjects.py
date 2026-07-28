from .database import Session
from .models import Subjects

db = Session()

subject = input("enter subject name ")
new_subject = Subjects(
    subject_name=subject
)
db.add(new_subject)
db.commit()
db.close()
