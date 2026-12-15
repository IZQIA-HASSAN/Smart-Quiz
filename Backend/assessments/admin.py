from django.contrib import admin

from .models import Option, Question, Quiz


class OptionInline(admin.TabularInline):
    model = Option
    extra = 4


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "quiz", "marks", "order")
    inlines = [OptionInline]


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ("title", "semester", "created_by", "is_published", "created_at")
    list_filter = ("semester", "is_published")