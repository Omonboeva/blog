from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Post, Category, Comment, Subscriber, UserProfile, Wishlist, RecentlyViewed
from .forms import RegisterForm, LoginForm, PostForm, CommentForm, ProfileForm
from .models import Post, Wishlist  # Wishlist modeli shu yerda bo'lishi kerak


# ── DECORATOR ──────────────────────────────────────────────
def author_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        try:
            profile = request.user.profile
            if not profile.is_author():
                messages.error(request, "Sizda bu sahifaga kirish huquqi yo'q.")
                return redirect('index')
        except UserProfile.DoesNotExist:
            messages.error(request, "Profil topilmadi.")
            return redirect('index')
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


# ── BOSH SAHIFA ─────────────────────────────────────────────
def index(request):
    posts = Post.objects.filter(published=True).select_related('author', 'category')
    featured_post = posts.filter(featured=True).first()
    recent_posts = posts.exclude(id=featured_post.id if featured_post else None)[:5]
    categories = Category.objects.all()
    popular_posts = posts.order_by('-views')[:4]
    wishlist_posts = None
    if request.user.is_authenticated:
        wishlist_posts = Wishlist.objects.filter(
            user=request.user
        ).select_related('post')

    context = {
        'featured_post': featured_post,
        'recent_posts': recent_posts,
        'categories': categories,
        'popular_posts': popular_posts,
        'wishlist_posts': wishlist_posts,
    }
    return render(request, 'blog/index.html', context)


# ── MAQOLA DETAIL ───────────────────────────────────────────
def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, published=True)
    post.increment_views()

    # Oxirgi ko'rilganlarni saqlash
    if request.user.is_authenticated:
        rv, _ = RecentlyViewed.objects.get_or_create(user=request.user, post=post)
        RecentlyViewed.objects.filter(user=request.user, post=post).update()
        # Faqat 10 tasini saqlash
        viewed_ids = RecentlyViewed.objects.filter(user=request.user).order_by('-viewed_at').values_list('id', flat=True)[:10]
        RecentlyViewed.objects.filter(user=request.user).exclude(id__in=list(viewed_ids)).delete()

    comments = post.comments.filter(approved=True).select_related('user')
    related_posts = Post.objects.filter(category=post.category, published=True).exclude(id=post.id)[:3]
    prev_post = Post.objects.filter(published=True, created_at__lt=post.created_at).order_by('-created_at').first()
    next_post = Post.objects.filter(published=True, created_at__gt=post.created_at).order_by('created_at').first()

    # Wishlist holati
    in_wishlist = False
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, post=post).exists()

    # Izoh qo'shish
    comment_form = CommentForm()
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, "Izoh qoldirish uchun tizimga kiring.")
            return redirect('login')
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.user = request.user
            comment.save()
            messages.success(request, "Izohingiz qo'shildi!")
            return redirect('post_detail', slug=slug)

    context = {
        'post': post,
        'comments': comments,
        'related_posts': related_posts,
        'prev_post': prev_post,
        'next_post': next_post,
        'in_wishlist': in_wishlist,
        'comment_form': comment_form,
    }
    return render(request, 'blog/post_detail.html', context)


# ── KATEGORIYA ──────────────────────────────────────────────
def category_list(request):
    categories = Category.objects.all()
    active_cat_slug = request.GET.get('cat', '')
    search_query = request.GET.get('q', '')

    posts = Post.objects.filter(published=True).select_related('author', 'category')

    if active_cat_slug:
        posts = posts.filter(category__slug=active_cat_slug)

    if search_query:
        posts = posts.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(excerpt__icontains=search_query)
        )

    paginator = Paginator(posts, 8)
    page_obj = paginator.get_page(request.GET.get('page'))
    active_category = Category.objects.filter(slug=active_cat_slug).first() if active_cat_slug else None

    context = {
        'categories': categories,
        'page_obj': page_obj,
        'active_cat_slug': active_cat_slug,
        'active_category': active_category,
        'search_query': search_query,
    }
    return render(request, 'blog/category.html', context)


# ── HAQIDA ──────────────────────────────────────────────────
def about(request):
    context = {
        'total_posts': Post.objects.filter(published=True).count(),
        'total_views': sum(Post.objects.filter(published=True).values_list('views', flat=True)),
        'total_subscribers': Subscriber.objects.filter(active=True).count(),
    }
    return render(request, 'blog/about.html', context)


# ── BOG'LANISH ──────────────────────────────────────────────
def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        message = request.POST.get('message', '').strip()
        if name and email and message:
            messages.success(request, f"Rahmat {name}! Xabaringiz qabul qilindi.")
            return redirect('contact')
        else:
            messages.error(request, "Barcha maydonlarni to'ldiring.")
    return render(request, 'blog/contact.html')


# ── OBUNA ───────────────────────────────────────────────────
def subscribe(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        if email:
            sub, created = Subscriber.objects.get_or_create(email=email)
            if created:
                messages.success(request, "Muvaffaqiyatli obuna bo'ldingiz!")
            else:
                messages.info(request, "Siz allaqachon obuna bo'lgansiz.")
        else:
            messages.error(request, "Email kiriting.")
    return redirect(request.META.get('HTTP_REFERER', '/'))


# ── AUTENTIFIKATSIYA ─────────────────────────────────────────
def register_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Xush kelibsiz, {user.first_name}!")
        return redirect('index')
    return render(request, 'blog/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    form = LoginForm(request, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f"Xush kelibsiz, {user.first_name or user.username}!")
        return redirect(request.GET.get('next', 'index'))
    return render(request, 'blog/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "Tizimdan chiqdingiz.")
    return redirect('index')


# ── PROFIL ──────────────────────────────────────────────────
@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    wishlist = Wishlist.objects.filter(user=request.user).select_related('post')
    recently_viewed = RecentlyViewed.objects.filter(user=request.user).select_related('post')[:10]
    my_posts = Post.objects.filter(author=request.user).order_by('-created_at')

    context = {
        'profile': profile,
        'wishlist': wishlist,
        'recently_viewed': recently_viewed,
        'my_posts': my_posts,
    }
    return render(request, 'blog/profile.html', context)


@login_required
def profile_edit(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            request.user.first_name = form.cleaned_data['first_name']
            request.user.last_name = form.cleaned_data['last_name']
            request.user.email = form.cleaned_data['email']
            request.user.save()
            form.save()
            messages.success(request, "Profil yangilandi!")
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile, initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        })
    return render(request, 'blog/profile_edit.html', {'form': form})


# ── WISHLIST ─────────────────────────────────────────────────
@login_required
def wishlist_toggle(request, slug):
    post = get_object_or_404(Post, slug=slug, published=True)
    obj, created = Wishlist.objects.get_or_create(user=request.user, post=post)
    if not created:
        obj.delete()
        messages.info(request, "Wishlistdan olib tashlandi.")
    else:
        messages.success(request, "Wishlistga qo'shildi!")
    return redirect(request.META.get('HTTP_REFERER', 'post_detail'))


@login_required
def wishlist_view(request):
    wishlist = Wishlist.objects.filter(user=request.user).select_related('post', 'post__category')
    return render(request, 'blog/wishlist.html', {'wishlist': wishlist})


# ── DASHBOARD ────────────────────────────────────────────────
@author_required
def dashboard(request):
    profile = request.user.profile
    current_filter = request.GET.get('filter', 'all')

    if profile.is_admin():
        base_posts = Post.objects.all().select_related('author', 'category')
    else:
        base_posts = Post.objects.filter(author=request.user).select_related('category')

    # Statistika uchun (har doim to'liq)
    total = base_posts.count()
    published_count = base_posts.filter(published=True).count()
    drafts_count = base_posts.filter(published=False).count()

    # Filter qo'llash
    if current_filter == 'published':
        posts = base_posts.filter(published=True)
    elif current_filter == 'drafts':
        posts = base_posts.filter(published=False)
    else:
        posts = base_posts

    posts = posts.order_by('-created_at')

    wishlist_posts = Wishlist.objects.filter(
        user=request.user
    ).select_related('post', 'post__author', 'post__category').order_by('-added_at')

    context = {
        'posts': posts,
        'total': total,
        'published': published_count,
        'drafts': drafts_count,
        'profile': profile,
        'wishlist_posts': wishlist_posts,
        'current_filter': current_filter,
    }
    return render(request, 'blog/dashboard/index1.html', context)


@author_required
def post_create(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Maqola yaratildi!")
        return redirect('dashboard')
    return render(request, 'blog/post_form.html', {'form': form, 'action': 'Yaratish'})


@author_required
def post_edit(request, slug):
    post = get_object_or_404(Post, slug=slug)
    profile = request.user.profile
    if not profile.is_admin() and post.author != request.user:
        messages.error(request, "Bu maqolani tahrirlay olmaysiz.")
        return redirect('dashboard')
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Maqola yangilandi!")
        return redirect('dashboard')
    return render(request, 'blog/post_form.html', {'form': form, 'action': 'Tahrirlash', 'post': post})


@author_required
def post_delete(request, slug):
    post = get_object_or_404(Post, slug=slug)
    profile = request.user.profile
    if not profile.is_admin() and post.author != request.user:
        messages.error(request, "Bu maqolani o'chira olmaysiz.")
        return redirect('dashboard')
    if request.method == 'POST':
        post.delete()
        messages.success(request, "Maqola o'chirildi.")
        return redirect('dashboard')
    return render(request, 'blog/post_delete.html', {'post': post})