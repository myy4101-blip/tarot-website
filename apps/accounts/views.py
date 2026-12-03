"""
accounts/views.py —— 注册/登录/退出/个人中心
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.views.generic import View, UpdateView, TemplateView
from django.urls import reverse_lazy, reverse
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from django import forms
from .models import User


# ============================================================
# 表单类
# ============================================================
class RegisterForm(forms.ModelForm):
    """注册表单"""
    password1 = forms.CharField(label='密码', widget=forms.PasswordInput,
                                 help_text='至少 6 位')
    password2 = forms.CharField(label='确认密码', widget=forms.PasswordInput,
                                help_text='再输入一遍以确认')

    class Meta:
        model = User
        fields = ('username', 'email', 'nickname')
        labels = {
            'username': '用户名',
            'email': '邮箱(可选)',
            'nickname': '昵称(可选)',
        }
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': '2-20 字符，字母/数字/中文'}),
            'email': forms.EmailInput(attrs={'placeholder': '选填'}),
            'nickname': forms.TextInput(attrs={'placeholder': '选填'}),
        }

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        from django.core.validators import RegexValidator
        import re
        if not re.match(r'^[a-zA-Z0-9_\u4e00-\u9fa5]{2,20}$', username):
            raise forms.ValidationError('用户名只能是字母、数字、下划线或中文，2-20 字')
        return username

    def clean_password2(self):
        p1 = self.cleaned_data.get('password1')
        p2 = self.cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('两次输入的密码不一致')
        if p1 and len(p1) < 6:
            raise forms.ValidationError('密码至少 6 位')
        return p2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    """登录表单"""
    username = forms.CharField(label='用户名', max_length=30)
    password = forms.CharField(label='密码', widget=forms.PasswordInput)


class ProfileForm(forms.ModelForm):
    """个人资料表单"""
    class Meta:
        model = User
        fields = ('nickname', 'email', 'avatar', 'bio')
        labels = {
            'nickname': '昵称',
            'email': '邮箱',
            'avatar': '头像 URL',
            'bio': '个人简介',
        }
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
        }


class PasswordChangeForm(forms.Form):
    """修改密码表单（自定义，避免旧密码要求）"""
    old_password = forms.CharField(label='当前密码', widget=forms.PasswordInput)
    new_password = forms.CharField(label='新密码', widget=forms.PasswordInput)
    confirm_password = forms.CharField(label='确认新密码', widget=forms.PasswordInput)

    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        cd = super().clean()
        op = cd.get('old_password')
        np = cd.get('new_password')
        cp = cd.get('confirm_password')
        if not self.user.check_password(op):
            raise forms.ValidationError('当前密码不对')
        if np != cp:
            raise forms.ValidationError('两次新密码不一致')
        if len(np or '') < 6:
            raise forms.ValidationError('新密码至少 6 位')
        return cd


# ============================================================
# 视图类
# ============================================================
class RegisterView(View):
    """注册"""
    template_name = 'accounts/register.html'

    def get(self, request):
        form = RegisterForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            next_url = request.GET.get('next', reverse('tarot:index'))
            return redirect(next_url)
        return render(request, self.template_name, {'form': form})


class LoginView(View):
    """登录"""
    template_name = 'accounts/login.html'

    def get(self, request):
        form = LoginForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(request,
                                username=form.cleaned_data['username'],
                                password=form.cleaned_data['password'])
            if user is not None:
                login(request, user)
                next_url = request.GET.get('next',
                            request.POST.get('next', reverse('tarot:index')))
                # 安全检查：next 不能是绝对 URL
                if next_url.startswith('http'):
                    next_url = reverse('tarot:index')
                return redirect(next_url)
            form.add_error(None, '用户名或密码不对')
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    """退出"""
    def get(self, request):
        logout(request)
        return redirect(reverse('tarot:index'))

    def post(self, request):
        logout(request)
        return redirect(reverse('tarot:index'))


@method_decorator(login_required, name='dispatch')
class ProfileView(View):
    """个人中心"""
    template_name = 'accounts/profile.html'

    def get(self, request):
        profile_form = ProfileForm(instance=request.user)
        pwd_form = PasswordChangeForm(request.user)
        return render(request, self.template_name, {
            'profile_form': profile_form,
            'pwd_form': pwd_form,
        })

    def post(self, request):
        action = request.POST.get('action')
        if action == 'profile':
            profile_form = ProfileForm(request.POST, instance=request.user)
            pwd_form = PasswordChangeForm(request.user)
            if profile_form.is_valid():
                profile_form.save()
                return redirect('accounts:profile')
        elif action == 'password':
            pwd_form = PasswordChangeForm(request.user, request.POST)
            profile_form = ProfileForm(instance=request.user)
            if pwd_form.is_valid():
                request.user.set_password(pwd_form.cleaned_data['new_password'])
                request.user.save()
                # 密码改了需要重新登录
                login(request, request.user)
                return redirect('accounts:profile')
        else:
            profile_form = ProfileForm(instance=request.user)
            pwd_form = PasswordChangeForm(request.user)
        return render(request, self.template_name, {
            'profile_form': profile_form,
            'pwd_form': pwd_form,
        })
