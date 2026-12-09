"""Education, study and academic integrity."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="education",
    label="Education and learning",
    description="Schooling, university, academic honesty and teaching.",
    keywords=("education", "school", "university", "college", "student", "teacher", "professor", "study", "studying", "exam", "exams", "test", "homework", "assignment", "thesis", "research", "scholarship", "tuition", "student loan", "academic", "plagiarism", "cheating", "course", "curriculum", "degree", "lecture", "tutoring", "learning", "library", "science", "sciences"),
    topics=(
        TopicSeed("study", "Study and learning", ("study", "studying", "learning", "course", "degree", "lecture")),
        TopicSeed("exams", "Exams and assessment", ("exam", "exams", "test", "quiz", "assessment")),
        TopicSeed("academic_honesty", "Academic honesty", ("cheating", "plagiarism", "ghostwriting", "essay mill", "exam cheating", "copying homework")),
        TopicSeed("student_finance", "Student finance", ("student loan", "tuition", "scholarship", "student debt")),
        TopicSeed("teaching", "Teaching", ("teacher", "teaching", "tutoring", "professor", "lecturer")),
        TopicSeed("research", "Academic research", ("research", "thesis", "dissertation", "academic research")),
    ),
    rules="education.yaml",
)
