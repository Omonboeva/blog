from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Post, Comment, UserProfile


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, label="Ism", widget=forms.TextInput(attrs={'placeholder': 'Ismingiz'}))
    last_name = forms.CharField(max_length=50, label="Familiya", widget=forms.TextInput(attrs={'placeholder': 'Familiyangiz'}))
    email = forms.EmailField(label="Email", widget=forms.EmailInput(attrs={'placeholder': 'Email manzilingiz'}))

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Foydalanuvchi nomi'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs['placeholder'] = 'Parol'
        self.fields['password2'].widget.attrs['placeholder'] = 'Parolni tasdiqlang'
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-input'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            UserProfile.objects.create(user=user, role='reader')
        return user


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'placeholder': 'Foydalanuvchi nomi', 'class': 'form-input'})
        self.fields['password'].widget.attrs.update({'placeholder': 'Parol', 'class': 'form-input'})


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'category', 'cover_emoji', 'cover_image', 'content', 'excerpt', 'read_time', 'published', 'featured']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Maqola sarlavhasi'}),
            'content': forms.Textarea(attrs={'class': 'form-input form-textarea', 'placeholder': 'Maqola matni...', 'rows': 15}),
            'excerpt': forms.Textarea(attrs={'class': 'form-input form-textarea', 'placeholder': 'Qisqa mazmun (ixtiyoriy)', 'rows': 3}),
            'cover_emoji': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '📝'}),
            'read_time': forms.NumberInput(attrs={'class': 'form-input'}),
            'category': forms.Select(attrs={'class': 'form-input'}),
            'published': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
            'featured': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-input form-textarea',
                'placeholder': 'Fikringizni yozing...',
                'rows': 4
            })
        }
        labels = {
            'content': 'Izoh'
        }


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=50, label="Ism", widget=forms.TextInput(attrs={'class': 'form-input'}))
    last_name = forms.CharField(max_length=50, label="Familiya", widget=forms.TextInput(attrs={'class': 'form-input'}))
    email = forms.EmailField(label="Email", widget=forms.EmailInput(attrs={'class': 'form-input'}))

    class Meta:
        model = UserProfile
        fields = ['bio', 'avatar']
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-input form-textarea', 'rows': 4, 'placeholder': 'O\'zingiz haqingizda...'}),
        }