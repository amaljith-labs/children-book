from django.shortcuts import render

from decimal import Decimal, InvalidOperation

from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render
from django.utils.cache import patch_vary_headers

from .models import Author, AuthorHighlight, Language, Specialty

from .models import Author, AuthorAward, Book, BookCategory

from .models import AboutShowcase, Award, TeamMember, VideoTestimonial, Faq

from .models import BlogPost



# Create your views here.
def home(request):
    latest_posts = list(
        BlogPost.objects.published()
        .select_related('author', 'category')[:4]
    )

    context = {
        'faqs': Faq.objects.for_page(Faq.Page.HOME),
        'latest_books': Book.objects.active()
            .select_related('author')
            .order_by('-created_at', '-id')[:8],

        # Blog section
        'blog_featured': latest_posts[0] if latest_posts else None,
        'blog_posts': latest_posts[1:],
    }

    return render(request, 'home.html', context)

def about(request):
    context = {
        'team': TeamMember.objects.filter(is_active=True),   # ordered by Meta
        'awards': Award.objects.filter(is_active=True),
        'showcase': AboutShowcase.objects.first(),           # None until set up in admin
        'testimonials': VideoTestimonial.objects.filter(is_active=True),
    }
    return render(request, 'about.html', context)


def services(request):
    context = {
        'faqs': Faq.objects.for_page(Faq.Page.SERVICES),
    }
    return render(request, 'services.html', context)


def _to_decimal(value):
    """A non-negative Decimal, or None when the value is empty or not a number."""
    try:
        number = Decimal(value)
    except (InvalidOperation, TypeError):
        return None
    return number if number.is_finite() and number >= 0 else None


BOOKS_PER_PAGE = 9      # three rows of three, as in the design

def books(request):
    params = request.GET

    # Read and clean what the filter form sent (?category=...&age=...&author=...&price_min=...)
    selected_categories = [c for c in params.getlist('category') if c and c != 'all']
    selected_ages = [a for a in params.getlist('age') if a in Book.AgeGroup.values]
    q = params.get('q', '').strip()                 # from the search box in the hero
    author = params.get('author', '').strip()
    price_min = params.get('price_min', '').strip()
    price_max = params.get('price_max', '').strip()

    queryset = (
        Book.objects.active()
        .select_related('author')                    # author name for every card in one query
        .filtered(
            categories=selected_categories,
            ages=selected_ages,
            price_min=_to_decimal(price_min),
            price_max=_to_decimal(price_max),
        )
    )
    for term in (q, author):
        if term:
            queryset = queryset.search(term)

    # An invalid or out-of-range ?page= falls back to a valid page instead of an error
    page_obj = Paginator(queryset, BOOKS_PER_PAGE).get_page(params.get('page'))

    # The current filters without "page", so the Previous / Next links keep them
    query = params.copy()
    query.pop('page', None)

    context = {
        'page_obj': page_obj,
        'categories': BookCategory.objects.all(),
        'authors': Author.objects.values_list('name', flat=True),
        'age_choices': Book.AgeGroup.choices,
        'selected_categories': selected_categories,
        'selected_ages': selected_ages,
        'q': q,
        'author': author,
        'price_min': price_min,
        'price_max': price_max,
        'querystring': query.urlencode(),
    }
    # The page script asks for just the results; a normal visit gets the full page
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    response = render(request, 'partials/book_results.html' if is_ajax else 'books.html', context)
    patch_vary_headers(response, ['X-Requested-With'])   # so the browser never mixes up the two versions
    return response


def book_detail(request, slug):
    book = get_object_or_404(
        Book.objects.active()
        .select_related('author')
        .prefetch_related('categories', 'author__highlights'),   # no extra query per row in the template
        slug=slug,
    )
    return render(request, 'book_detail.html', {'book': book})


def authors(request):
    return render(request, 'authors.html')





AUTHORS_PER_PAGE = 16       # three rows of four

def authors(request):
    params = request.GET

    # Options come from the database, so what the page offers can always be matched
    languages = list(Language.objects.filter(authors__is_active=True).distinct())
    specialties = list(Specialty.objects.filter(authors__is_active=True).distinct())

    # Roles are whatever you typed on the authors. "Illustrator" and "illustrator" are listed once.
    roles_found = {}
    for text in Author.objects.active().exclude(role='').order_by('role').values_list('role', flat=True).distinct():
        roles_found.setdefault(text.strip().lower(), text.strip())
    roles = sorted(roles_found.values(), key=str.lower)

    # Read and clean what the filter bar sent (?q=...&role=...&language=...&sort=...&specialty=...)
    q = params.get('q', '').strip()
    role = roles_found.get(params.get('role', '').strip().lower(), '')
    language = params.get('language', '')
    specialty = params.get('specialty', '')
    sort = params.get('sort', Author.Sort.POPULAR.value)

    if sort not in Author.Sort.values:
        sort = Author.Sort.POPULAR.value
    if language not in {item.slug for item in languages}:
        language = ''
    if specialty not in {item.slug for item in specialties}:
        specialty = ''

    queryset = (
        Author.objects.active()
        .with_book_count()                       # used by "Most Popular"
        .filtered(q=q, role=role, language=language, specialty=specialty)
        .ordered(sort)
    )

    # An invalid or out-of-range ?page= falls back to a valid page instead of an error
    page_obj = Paginator(queryset, AUTHORS_PER_PAGE).get_page(params.get('page'))

    # The current filters without "page", so the Previous / Next links keep them
    query = params.copy()
    query.pop('page', None)

    context = {
        'page_obj': page_obj,
        'roles': roles,
        'languages': languages,
        'specialties': specialties,
        'sort_choices': Author.Sort.choices,
        'q': q,
        'role': role,
        'language': language,
        'specialty': specialty,
        'sort': sort,
        'querystring': query.urlencode(),
        'stats': {
            'creators': Author.objects.active().count(),
            'awards': AuthorAward.objects.filter(author__is_active=True).count(),
            'languages': len(languages),
        },
    }

    # The page script asks for just the results; a normal visit gets the full page
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    response = render(request, 'partials/author_results.html' if is_ajax else 'authors.html', context)
    patch_vary_headers(response, ['X-Requested-With'])   # so the browser never mixes up the two versions
    return response


def author_detail(request, slug):
    author = get_object_or_404(
        Author.objects.active().prefetch_related('awards'),     # the award cards in one query
        slug=slug,
    )
    return render(request, 'author_detail.html', {'author': author})


def faq(request):
    # Every active question, from every page, in the order you set in the admin.
    # A question typed on two pages (for example Home and Services) is only listed once.
    seen = set()
    faqs = []
    for item in Faq.objects.active():
        key = item.question.strip().lower()
        if key in seen:
            continue
        seen.add(key)
        faqs.append(item)

    return render(request, 'faq.html', {'faqs': faqs})


BLOG_POSTS_PER_PAGE = 9      # three rows of three under the featured article


def blog(request):
    posts = BlogPost.objects.published().select_related('author', 'category')

    # The newest article is the big one at the top; the rest are paginated below it
    featured = posts.first()
    rest = posts.exclude(pk=featured.pk) if featured else posts.none()

    # An invalid or out-of-range ?page= falls back to a valid page instead of an error
    page_obj = Paginator(rest, BLOG_POSTS_PER_PAGE).get_page(request.GET.get('page'))

    context = {
        'has_posts': featured is not None,
        'featured': featured if page_obj.number == 1 else None,   # only on the first page
        'page_obj': page_obj,
    }
    return render(request, 'blog.html', context)


def blog_detail(request, slug):
    # Staff can open drafts and scheduled articles to preview them; everyone else gets a 404
    visible = BlogPost.objects.all() if request.user.is_staff else BlogPost.objects.published()
    post = get_object_or_404(visible.select_related('author', 'category'), slug=slug)

    latest_posts = (
        BlogPost.objects.published()
        .select_related('author', 'category')
        .exclude(pk=post.pk)[:3]
    )
    return render(request, 'blog_detail.html', {'post': post, 'latest_posts': latest_posts})