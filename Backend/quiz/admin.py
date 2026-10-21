from django.contrib import admin
from .models import Quiz , attempt , Answer , questions , Choice
# Register your models here.

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4

@admin.register(questions)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text" ,"quiz" , "question_type" ,"marks" )
    list_filter = ("quiz", "question_type")
    inlines = [ChoiceInline]


class Questioninline(admin.StackedInline):
    model = questions
    extra = 0
    show_change_link = True

@admin.register(Quiz)
class QuizAdmin(admin . ModelAdmin):
    list_display = ("title" , "quiz_subject" , "quiz_id" ,"is_published" , "teacher")
    list_filter = ("is_published" , "teacher")
    search_fields = ("title",)
    inlines = [Questioninline]

class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 0
    readonly_fields = ("is_correct" , "marks_awarded")


@admin.register(attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("student" ,"attempt_number" , "status"  ,"total_marks")
    list_filter = ("status", "quiz")
    inlines = [AnswerInline]
    exclude = ("score",)