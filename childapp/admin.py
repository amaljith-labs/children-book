from django.contrib import admin
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.html import format_html

from .models import (
    AboutShowcase, Author, AuthorAward, AuthorHighlight, Award, Book, BookCategory, Faq, Language, Specialty,
    BlogAuthor, BlogCategory, BlogPost, TeamMember, VideoTestimonial,
)


def _thumb(image, width=42, height=48):
    if not image:
        return '-'
    return format_html(
        '<img src="{}" style="width:{}px;height:{}px;object-fit:cover;border-radius:4px;">',
        image.url, width, height,
    )


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('photo_preview', 'name', 'role', 'order', 'is_active')
    list_display_links = ('photo_preview', 'name')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'role')
    ordering = ('order', 'id')

    @admin.display(description='Photo')
    def photo_preview(self, obj):
        return _thumb(obj.photo)


@admin.register(Award)
class AwardAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'title', 'order', 'is_active')
    list_display_links = ('image_preview', 'title')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title',)
    ordering = ('order', 'id')

    @admin.display(description='Badge')
    def image_preview(self, obj):
        return _thumb(obj.image, 48, 48)


@admin.register(VideoTestimonial)
class VideoTestimonialAdmin(admin.ModelAdmin):
    list_display = ('thumb_preview', 'name', 'role', 'order', 'is_active')
    list_display_links = ('thumb_preview', 'name')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'role')
    ordering = ('order', 'id')

    @admin.display(description='Thumbnail')
    def thumb_preview(self, obj):
        return _thumb(obj.thumbnail, 40, 60)


@admin.register(AboutShowcase)
class AboutShowcaseAdmin(admin.ModelAdmin):
    """Single-row settings: no add button once the row exists, no delete."""

    def has_add_permission(self, request):
        return not AboutShowcase.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        # Jump straight to the one row instead of showing a list of one
        obj = AboutShowcase.objects.first()
        if obj:
            return redirect(reverse(
                f'admin:{self.opts.app_label}_{self.opts.model_name}_change',
                args=[obj.pk],
            ))
        return super().changelist_view(request, extra_context)


@admin.register(Faq)
class FaqAdmin(admin.ModelAdmin):
    list_display = ('question', 'page', 'order', 'is_active')
    list_display_links = ('question',)
    list_editable = ('page', 'order', 'is_active')
    list_filter = ('page', 'is_active')
    search_fields = ('question', 'answer')
    ordering = ('page', 'order', 'id')
    save_as = True   # "Save as new" button: copy a question to another page by changing the page


class AuthorHighlightInline(admin.TabularInline):
    model = AuthorHighlight
    extra = 3
    max_num = 6


class AuthorAwardInline(admin.TabularInline):
    model = AuthorAward
    extra = 3


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order')
    list_editable = ('order',)
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('photo_preview', 'name', 'role', 'is_verified', 'is_active')
    list_display_links = ('photo_preview', 'name')
    list_editable = ('is_active',)
    list_filter = ('is_active', 'languages', 'specialties')
    search_fields = ('name',)          # also needed for the author search box on the Book form
    filter_horizontal = ('languages', 'specialties')
    inlines = [AuthorHighlightInline, AuthorAwardInline]

    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'role', 'photo', 'bio', 'is_verified', 'is_active'),
        }),
        ('Used by the Authors page filters', {
            'fields': ('languages', 'specialties'),
        }),
        ('Author page: header', {
            'fields': ('eyebrow', 'eyebrow_note', 'headline'),
        }),
        ('Author page: quote box', {
            'fields': ('quote', 'quote_source', 'quote_note'),
        }),
        ('Author page: biography', {
            'fields': ('biography', 'synopsis'),
        }),
        ('Author page: notable translations', {
            'fields': ('translations_badge', 'translations_percent', 'translations_note'),
        }),
        ('Author page: honors section', {
            'fields': ('awards_summary',),
        }),
    )

    @admin.display(description='Photo')
    def photo_preview(self, obj):
        return _thumb(obj.photo, 40, 48)


@admin.register(BookCategory)
class BookCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order')
    list_editable = ('order',)
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('cover_preview', 'title', 'author', 'age_group', 'price', 'rating', 'order', 'is_active')
    list_display_links = ('cover_preview', 'title')
    list_editable = ('price', 'order', 'is_active')
    list_filter = ('is_active', 'age_group', 'categories')
    list_select_related = ('author',)
    search_fields = ('title', 'author__name')
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ('author',)
    filter_horizontal = ('categories',)

    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'author', 'categories', 'age_group', 'cover', 'order', 'is_active'),
        }),
        ('Book page: details table', {
            'fields': ('eyebrow', 'eyebrow_note', 'isbn', 'binding', 'published_on',
                       'publisher', 'edition', 'pages', 'language'),
        }),
        ('Rating and price', {
            'fields': ('rating', 'rating_count', 'review_count', 'price'),
        }),
        ('Book page: summary section', {
            'fields': ('summary', 'summary_image', 'buy_url'),
        }),
    )

    @admin.display(description='Cover')
    def cover_preview(self, obj):
        return _thumb(obj.cover, 48, 48)


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order')
    list_editable = ('order',)
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(BlogAuthor)
class BlogAuthorAdmin(admin.ModelAdmin):
    list_display = ('photo_preview', 'name', 'designation')
    list_display_links = ('photo_preview', 'name')
    search_fields = ('name', 'designation')

    @admin.display(description='Photo')
    def photo_preview(self, obj):
        return _thumb(obj.photo, 40, 40)


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('cover_preview', 'title', 'category', 'author', 'published_on', 'is_published')
    list_display_links = ('cover_preview', 'title')
    list_editable = ('is_published',)
    list_filter = ('is_published', 'category', 'author')
    list_select_related = ('category', 'author')
    search_fields = ('title', 'excerpt')
    date_hierarchy = 'published_on'
    prepopulated_fields = {'slug': ('title',)}

    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'category', 'author', 'cover', 'published_on', 'is_published'),
        }),
        ('Article', {
            'fields': ('excerpt', 'content'),
        }),
    )

    @admin.display(description='Cover')
    def cover_preview(self, obj):
        return _thumb(obj.cover, 64, 44)