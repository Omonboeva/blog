from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Nomi")
    slug = models.SlugField(unique=True, blank=True)
    emoji = models.CharField(max_length=10, default="📝", verbose_name="Emoji")
    description = models.TextField(blank=True, verbose_name="Tavsif")

    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('category_list') + f'?cat={self.slug}'

    def post_count(self):
        return self.posts.filter(published=True).count()


class Post(models.Model):
    title = models.CharField(max_length=200, verbose_name="Sarlavha")
    slug = models.SlugField(unique=True, blank=True, max_length=250)
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Muallif")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='posts', verbose_name="Kategoriya")
    content = models.TextField(verbose_name="Matn")
    excerpt = models.TextField(max_length=300, blank=True, verbose_name="Qisqa mazmun")
    cover_emoji = models.CharField(max_length=10, default="📝", verbose_name="Muqova emoji")
    cover_image = models.ImageField(upload_to='covers/', blank=True, null=True, verbose_name="Muqova rasmi")
    read_time = models.PositiveIntegerField(default=5, verbose_name="O'qish vaqti (daqiqa)")
    views = models.PositiveIntegerField(default=0, verbose_name="Ko'rishlar")
    published = models.BooleanField(default=False, verbose_name="Nashr qilingan")
    featured = models.BooleanField(default=False, verbose_name="Tavsiya etilgan")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Maqola"
        verbose_name_plural = "Maqolalar"
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Post.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        if not self.excerpt and self.content:
            self.excerpt = self.content[:250] + '...'
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('post_detail', kwargs={'slug': self.slug})

    def increment_views(self):
        self.views += 1
        self.save(update_fields=['views'])

    def comment_count(self):
        return self.comments.filter(approved=True).count()


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name="Maqola")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Foydalanuvchi")
    content = models.TextField(verbose_name="Izoh", default='')
    approved = models.BooleanField(default=True, verbose_name="Tasdiqlangan")
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        verbose_name = "Izoh"
        verbose_name_plural = "Izohlar"
        ordering = ['created_at']

    def __str__(self):
        return f"{self.user.username} — {self.post.title[:40]}"


class Subscriber(models.Model):
    email = models.EmailField(unique=True, verbose_name="Email")
    subscribed_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Obunachi"
        verbose_name_plural = "Obunachilар"

    def __str__(self):
        return self.email


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('author', 'Muallif'),
        ('reader', "O'quvchi"),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='reader', verbose_name="Rol")
    bio = models.TextField(blank=True, verbose_name="Bio")
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name="Avatar")

    class Meta:
        verbose_name = "Foydalanuvchi profili"
        verbose_name_plural = "Foydalanuvchi profillari"

    def __str__(self):
        return f"{self.user.username} ({self.role})"

    def is_admin(self):
        return self.role == 'admin' or self.user.is_superuser

    def is_author(self):
        return self.role in ('admin', 'author') or self.user.is_superuser


class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist', verbose_name="Foydalanuvchi")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='wishlisted_by', verbose_name="Maqola")
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Wishlist"
        verbose_name_plural = "Wishlistlar"
        unique_together = ('user', 'post')
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user.username} — {self.post.title[:40]}"


class RecentlyViewed(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recently_viewed', verbose_name="Foydalanuvchi")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='viewed_by', verbose_name="Maqola")
    viewed_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Oxirgi ko'rilgan"
        verbose_name_plural = "Oxirgi ko'rilganlar"
        unique_together = ('user', 'post')
        ordering = ['-viewed_at']

    def __str__(self):
        return f"{self.user.username} — {self.post.title[:40]}"